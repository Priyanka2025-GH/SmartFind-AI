
from database.db import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash


def register_user(full_name, email, password):
    connection = get_db_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor()

        password_hash = generate_password_hash(password)

        query = """
            INSERT INTO users (full_name, email, password_hash)
            VALUES (%s, %s, %s)
        """

        cursor.execute(query, (full_name, email, password_hash))
        connection.commit()

        return True, "Registration successful."

    except Exception as error:
        connection.rollback()
        print("Registration Error:", error)

        if "Duplicate" in str(error):
            return False, "Email already registered."

        return False, "Registration failed."

    finally:
        if cursor:
            cursor.close()
        connection.close()


def login_user(email, password):
    connection = get_db_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        if user and check_password_hash(user["password_hash"], password):
            return {
                "user_id": user["user_id"],
                "full_name": user["full_name"],
                "email": user["email"]
            }

        return None

    except Exception as error:
        print("Login Error:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()
