
from getpass import getpass
from models.admin import create_admin


def main():
    print("\n===== SmartFind AI - Create Admin =====\n")

    full_name = input("Enter Admin Name: ").strip()
    email = input("Enter Admin Email: ").strip().lower()
    password = getpass("Enter Admin Password: ")
    confirm_password = getpass("Confirm Admin Password: ")

    if not full_name or not email or not password:
        print("\nAll fields are required.")
        return

    if len(password) < 8:
        print("\nPassword must be at least 8 characters.")
        return

    if password != confirm_password:
        print("\nPasswords do not match.")
        return

    success, message = create_admin(full_name, email, password)

    print("\n" + message)


if __name__ == "__main__":
    main()
