import hashlib
import hmac
import os
import secrets
import sqlite3
import subprocess
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "ims.db")
BILL_DIR = os.path.join(BASE_DIR, "bill")
IMAGES_DIR = os.path.join(BASE_DIR, "images")

DEFAULT_ADMIN_NAME = "Admin"
DEFAULT_ADMIN_EMAIL = "admin@ims.local"
DEFAULT_ADMIN_PASSWORD = "admin123"

SESSION_TTL_SECONDS = 60
HASH_PREFIX = "pbkdf2$"
PBKDF2_ITERATIONS = 100_000


def connect_db():
    return sqlite3.connect(database=DB_PATH)


def is_hashed_password(stored_value):
    return isinstance(stored_value, str) and stored_value.startswith(HASH_PREFIX)


def hash_password(password, salt_hex=None):
    if salt_hex is None:
        salt = os.urandom(16)
        salt_hex = salt.hex()
    else:
        salt = bytes.fromhex(salt_hex)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )
    return f"{HASH_PREFIX}{salt_hex}${digest.hex()}"


def verify_password(password, stored_value):
    if not isinstance(stored_value, str) or not stored_value:
        return False
    if stored_value.startswith(HASH_PREFIX):
        try:
            _, salt_hex, expected_hex = stored_value.split("$", 2)
            actual = hash_password(password, salt_hex)
            return hmac.compare_digest(actual, stored_value)
        except (ValueError, TypeError):
            return False
    # Support legacy salt:digest format (as used in reference project)
    if ":" in stored_value:
        salt_hex, expected_hex = stored_value.split(":", 1)
        if len(salt_hex) == 32 and len(expected_hex) == 64:
            try:
                salt = bytes.fromhex(salt_hex)
                digest = hashlib.pbkdf2_hmac(
                    "sha256",
                    password.encode("utf-8"),
                    salt,
                    PBKDF2_ITERATIONS,
                ).hex()
                return hmac.compare_digest(digest, expected_hex)
            except (ValueError, TypeError):
                pass
    # Legacy plaintext fallback so existing records continue to work
    return hmac.compare_digest(password, stored_value)


def ensure_db():
    os.makedirs(BILL_DIR, exist_ok=True)
    seeded_admin = False
    con = connect_db()
    try:
        cur = con.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS employee("
            "eid INTEGER PRIMARY KEY AUTOINCREMENT,"
            "name text,email text,gender text,contact text,"
            "dob text,doj text,pass text,utype text,"
            "address text,salary text)"
        )
        cur.execute(
            "CREATE TABLE IF NOT EXISTS supplier("
            "invoice INTEGER PRIMARY KEY AUTOINCREMENT,"
            "name text,contact text,desc text)"
        )
        cur.execute(
            "CREATE TABLE IF NOT EXISTS category("
            "cid INTEGER PRIMARY KEY AUTOINCREMENT,"
            "name text)"
        )
        cur.execute(
            "CREATE TABLE IF NOT EXISTS product("
            "pid INTEGER PRIMARY KEY AUTOINCREMENT,"
            "Category text,Supplier text,name text,"
            "price text,qty text,status text)"
        )
        cur.execute(
            "CREATE TABLE IF NOT EXISTS app_sessions("
            "token TEXT PRIMARY KEY,"
            "eid INTEGER NOT NULL,"
            "expires_at REAL NOT NULL)"
        )

        # Clean up expired sessions
        cur.execute("DELETE FROM app_sessions WHERE expires_at < ?", (time.time(),))

        # Ensure at least one Admin account exists so the Admin panel is accessible
        cur.execute("SELECT COUNT(*) FROM employee WHERE utype='Admin'")
        admin_count = cur.fetchone()[0]
        if admin_count == 0:
            cur.execute(
                "INSERT INTO employee(name,email,gender,contact,dob,doj,pass,utype,address,salary) "
                "VALUES(?,?,?,?,?,?,?,?,?,?)",
                (
                    DEFAULT_ADMIN_NAME,
                    DEFAULT_ADMIN_EMAIL,
                    "Other",
                    "",
                    "",
                    time.strftime("%d-%m-%Y"),
                    hash_password(DEFAULT_ADMIN_PASSWORD),
                    "Admin",
                    "",
                    "0",
                ),
            )
            seeded_admin = True

        con.commit()
    finally:
        con.close()
    return seeded_admin


def has_default_admin_credentials():
    """Return True if the seeded default admin account still uses the default password."""
    con = connect_db()
    try:
        cur = con.cursor()
        cur.execute(
            "SELECT pass FROM employee WHERE LOWER(email)=LOWER(?) AND utype='Admin'",
            (DEFAULT_ADMIN_EMAIL,),
        )
        row = cur.fetchone()
        if not row:
            return False
        return verify_password(DEFAULT_ADMIN_PASSWORD, row[0])
    except sqlite3.Error:
        return False
    finally:
        con.close()


def authenticate(identifier, password, expected_role=None):
    identifier = identifier.strip()
    if not identifier or not password:
        return {"ok": False, "error": "Employee ID/Name/Email and Password are required."}

    con = connect_db()
    try:
        cur = con.cursor()
        cur.execute(
            "SELECT eid, name, email, pass, utype FROM employee "
            "WHERE CAST(eid AS TEXT)=? OR LOWER(email)=LOWER(?) OR LOWER(name)=LOWER(?)",
            (identifier, identifier, identifier),
        )
        rows = cur.fetchall()
        matched = next((r for r in rows if verify_password(password, r[3])), None)
        if matched is None:
            return {"ok": False, "error": "Invalid Employee ID/Name/Email or Password."}

        eid, name, email, stored_pass, utype = matched

        # Upgrade legacy plaintext password hash seamlessly on successful login
        if not is_hashed_password(stored_pass):
            cur.execute(
                "UPDATE employee SET pass=? WHERE eid=?",
                (hash_password(password), eid),
            )
            con.commit()
    finally:
        con.close()

    if expected_role and utype != expected_role:
        target_portal = "Admin" if utype == "Admin" else "Employee"
        return {
            "ok": False,
            "error": f"This account is registered as {target_portal}. Please switch to the {target_portal} Login tab.",
        }

    return {
        "ok": True,
        "user": {
            "eid": eid,
            "name": name or email or str(eid),
            "email": email or "",
            "utype": utype,
        },
    }


def create_session(eid):
    token = secrets.token_urlsafe(32)
    expires_at = time.time() + SESSION_TTL_SECONDS
    con = connect_db()
    try:
        cur = con.cursor()
        cur.execute("DELETE FROM app_sessions WHERE expires_at < ?", (time.time(),))
        cur.execute(
            "INSERT INTO app_sessions(token, eid, expires_at) VALUES(?, ?, ?)",
            (token, eid, expires_at),
        )
        con.commit()
    finally:
        con.close()
    return token


def consume_session(token, required_role):
    if not token:
        return None
    con = connect_db()
    try:
        cur = con.cursor()
        cur.execute(
            "SELECT eid, expires_at FROM app_sessions WHERE token=?",
            (token,),
        )
        sess = cur.fetchone()
        if sess is None:
            return None
        eid, expires_at = sess
        cur.execute("DELETE FROM app_sessions WHERE token=?", (token,))
        con.commit()
        if expires_at < time.time():
            return None

        cur.execute(
            "SELECT eid, name, email, utype FROM employee WHERE eid=?",
            (eid,),
        )
        user = cur.fetchone()
        if user is None or user[3] != required_role:
            return None
        return {
            "eid": user[0],
            "name": user[1] or user[2] or str(user[0]),
            "email": user[2] or "",
            "utype": user[3],
        }
    finally:
        con.close()


def extract_session_arg(argv=None):
    args = sys.argv[1:] if argv is None else argv
    for i, arg in enumerate(args):
        if arg == "--session" and i + 1 < len(args):
            return args[i + 1]
    return None


def launch_login(default_role="Admin"):
    args = [sys.executable, os.path.join(BASE_DIR, "login.py")]
    if default_role in ("Admin", "Employee"):
        args.extend(["--role", default_role])
    subprocess.Popen(args, cwd=BASE_DIR)


def launch_role_portal(user):
    token = create_session(user["eid"])
    target_script = "dashboard.py" if user["utype"] == "Admin" else "billing.py"
    target_path = os.path.join(BASE_DIR, target_script)
    subprocess.Popen(
        [sys.executable, target_path, "--session", token],
        cwd=BASE_DIR,
    )
