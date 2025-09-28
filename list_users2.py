from database2 import SessionLocal, User

def list_all_users():
    db = SessionLocal()
    try:
        # Query all users from the database
        users = db.query(User).all()
        if users:
            print(f"{'Username':<20} {'Is Active':<10}  {'role'}")
            print("-" * 60)
            for user in users:
                print(f"{user.username:<20} {str(user.is_active):<10} {user.role}")
        else:
            print("No users found in the database.")
    finally:
        db.close()

if __name__ == "__main__":
    list_all_users()