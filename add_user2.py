# add_user.py

from database2 import SessionLocal, User
import bcrypt
# from utils import get_password_hash
def create_user(username: str, role: str = "user", is_active: bool = True):
    db = SessionLocal()
    try:
        # Check if the user already exists
        existing_user = db.query(User).filter(User.username == username).first()
        if existing_user:
            print(f"User '{username}' already exists.")
            return

        # Hash the password
        # hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        # hashed_password = get_password_hash(password)
        # Create a new user instance
        new_user = User(username=username,role=role, is_active=is_active)

        # Add and commit the new user
        db.add(new_user)
        db.commit()
        print(f"User '{username}' created successfully with role '{role}'.")
    finally:
        db.close()

def delete_user(username: str):
    db = SessionLocal()
    try:
        # Check if the user exists
        user = db.query(User).filter(User.username == username).first()
        if user:
            # Delete the user
            db.delete(user)
            db.commit()
            print(f"User '{username}' has been deleted.")
        else:
            print(f"User '{username}' does not exist.")
    finally:
        db.close()

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Add user:    python add_user2.py add <username> [role]")
        print("  Delete user: python add_user2.py delete <username>")
    else:
        command = sys.argv[1]
        if command == "add":
            if 4 <= len(sys.argv) <= 5:
                username = sys.argv[2]
                # password = sys.argv[3]
                role = sys.argv[4] if len(sys.argv) == 5 else "user"
                create_user(username, role)
            else:
                print("Invalid command or arguments.")
                print("Usage:")
                print("  Add user:    python add_user2.py add <username> [role]")
        elif command == "delete" and len(sys.argv) == 3:
            delete_user(sys.argv[2])
        else:
            print("Invalid command or arguments.")
            print("Usage:")
            print("  Add user:    python add_user2.py add <username> [role]")
            print("  Delete user: python add_user2.py delete <username>")