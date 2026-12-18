
from database.db import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash


def create_admin(full_name, email, password):
    connection = get_db_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor()

        password_hash = generate_password_hash(password)

        query = """
            INSERT INTO admins (username, full_name, email, password_hash)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            ("admin", full_name, email, password_hash)
        )

        connection.commit()

        return True, "Admin account created successfully."

    except Exception as error:
        connection.rollback()
        print("Admin Creation Error:", error)

        if "Duplicate" in str(error):
            return False, "Admin username or email already exists."

        return False, "Admin creation failed."

    finally:
        if cursor:
            cursor.close()
        connection.close()


def login_admin(identifier, password):
    connection = get_db_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT * FROM admins
            WHERE username = %s OR email = %s
            """,
            (identifier, identifier)
        )

        admin = cursor.fetchone()

        if admin and check_password_hash(
            admin["password_hash"], password
        ):
            return {
                "admin_id": admin["admin_id"],
                "username": admin["username"],
                "full_name": admin["full_name"],
                "email": admin["email"]
            }

        return None

    except Exception as error:
        print("Admin Login Error:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()
