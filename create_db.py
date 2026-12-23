from auth import DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD, ensure_db


def create_db():
    seeded_admin = ensure_db()
    if seeded_admin:
        print(
            f"Database initialized. Default Admin created -> "
            f"Email: {DEFAULT_ADMIN_EMAIL} | Password: {DEFAULT_ADMIN_PASSWORD}"
        )
    else:
        print("Database initialized.")


if __name__ == "__main__":
    create_db()
