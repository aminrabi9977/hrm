# #!/usr/bin/env python3
# """
# Database migration script for Telegram bot integration
# This script ensures the database has all required columns and structure
# """

# import sqlite3
# import os
# from datetime import datetime
# from database2 import Base, engine, SessionLocal, User
# from sqlalchemy import text

# def check_and_update_database():
#     """Check database structure and add missing columns if needed"""
#     db_path = "users.db"
    
#     print(f"Checking database structure at: {db_path}")
    
#     # Create tables if they don't exist
#     print("Creating tables if they don't exist...")
#     Base.metadata.create_all(bind=engine)
    
#     # Check for required columns and add them if missing
#     db = SessionLocal()
    
#     try:
#         # Check if required columns exist
#         required_columns = {
#             'daily_message_count': 'INTEGER DEFAULT 0',
#             'last_interaction_data': 'DATETIME',
#             'deactivated_at': 'DATETIME'
#         }
        
#         # Get existing columns
#         result = db.execute(text("PRAGMA table_info(users)"))
#         existing_columns = [row[1] for row in result]
        
#         print(f"Existing columns: {existing_columns}")
        
#         # Add missing columns
#         for column_name, column_type in required_columns.items():
#             if column_name not in existing_columns:
#                 print(f"Adding missing column: {column_name}")
#                 try:
#                     db.execute(text(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}"))
#                     db.commit()
#                     print(f"✓ Added column: {column_name}")
#                 except Exception as e:
#                     print(f"✗ Error adding column {column_name}: {e}")
        
#         # Ensure admin user exists
#         admin_user = db.query(User).filter(User.username == "admin").first()
#         if not admin_user:
#             print("Creating admin user...")
#             admin_user = User(
#                 username="admin",
#                 role="admin",
#                 is_active=True,
#                 daily_message_count=0,
#                 last_interaction_data=datetime.utcnow()
#             )
#             db.add(admin_user)
#             db.commit()
#             print("✓ Admin user created")
#         else:
#             # Update admin user to ensure it has admin role
#             if admin_user.role != "admin":
#                 admin_user.role = "admin"
#                 db.commit()
#                 print("✓ Admin user role updated")
        
#         # Update any existing users that don't have the new fields set
#         users_without_data = db.query(User).filter(
#             User.last_interaction_data.is_(None)
#         ).all()
        
#         for user in users_without_data:
#             user.last_interaction_data = datetime.utcnow()
#             user.daily_message_count = user.daily_message_count or 0
        
#         if users_without_data:
#             db.commit()
#             print(f"✓ Updated {len(users_without_data)} users with missing data")
        
#         print("Database migration completed successfully!")
        
#     except Exception as e:
#         print(f"Error during migration: {e}")
#         db.rollback()
#     finally:
#         db.close()

# def verify_database_structure():
#     """Verify that all required tables and columns exist"""
#     db = SessionLocal()
    
#     try:
#         # Test basic database operations
#         users = db.query(User).all()
#         print(f"Database verification successful. Found {len(users)} users.")
        
#         # Test creating a test user (will be deleted)
#         test_user = User(
#             username="test_migration",
#             role="user",
#             is_active=True,
#             daily_message_count=0,
#             last_interaction_data=datetime.utcnow()
#         )
#         db.add(test_user)
#         db.commit()
        
#         # Delete test user
#         db.delete(test_user)
#         db.commit()
        
#         print("✓ Database structure verification passed")
        
#     except Exception as e:
#         print(f"✗ Database verification failed: {e}")
#         return False
#     finally:
#         db.close()
    
#     return True

# def backup_database():
#     """Create a backup of the current database"""
#     db_path = "users.db"
#     backup_path = f"users_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    
#     try:
#         if os.path.exists(db_path):
#             import shutil
#             shutil.copy2(db_path, backup_path)
#             print(f"✓ Database backed up to: {backup_path}")
#             return backup_path
#         else:
#             print("No existing database found to backup")
#             return None
#     except Exception as e:
#         print(f"✗ Failed to backup database: {e}")
#         return None

# def main():
#     """Main migration function"""
#     print("=== Telegram Bot Database Migration ===")
    
#     # Create backup
#     print("\n1. Creating database backup...")
#     backup_path = backup_database()
    
#     # Check and update database
#     print("\n2. Checking and updating database structure...")
#     check_and_update_database()
    
#     # Verify database
#     print("\n3. Verifying database structure...")
#     if verify_database_structure():
#         print("\n✅ Migration completed successfully!")
#         print("Your database is ready for the Telegram bot.")
        
#         if backup_path:
#             print(f"\n💾 Backup saved at: {backup_path}")
#             print("You can delete this backup file if everything works correctly.")
#     else:
#         print("\n❌ Migration failed!")
#         print("Please check the errors above and try again.")
        
#         if backup_path:
#             print(f"\n💾 Your original database backup is at: {backup_path}")

# if __name__ == "__main__":
#     main()

# # --------------------------------------------------------------------------------------------
# !/usr/bin/env python3
# """
# Database migration script for Telegram bot integration
# This script ensures the database has all required columns and structure
# """

# import sqlite3
# import os
# from datetime import datetime
# from database2 import Base, engine, SessionLocal, User
# from sqlalchemy import text

# def check_and_update_database():
#     """Check database structure and add missing columns if needed"""
#     db_path = "users.db"
    
#     print(f"Checking database structure at: {db_path}")
    
#     # Create tables if they don't exist
#     print("Creating tables if they don't exist...")
#     Base.metadata.create_all(bind=engine)
    
#     # Check for required columns and add them if missing
#     db = SessionLocal()
    
#     try:
#         # Check if required columns exist
#         required_columns = {
#             'daily_message_count': 'INTEGER DEFAULT 0',
#             'last_interaction_data': 'DATETIME',
#             'deactivated_at': 'DATETIME'
#         }
        
#         # Get existing columns
#         result = db.execute(text("PRAGMA table_info(users)"))
#         existing_columns = [row[1] for row in result]
        
#         print(f"Existing columns: {existing_columns}")
        
#         # Add missing columns
#         for column_name, column_type in required_columns.items():
#             if column_name not in existing_columns:
#                 print(f"Adding missing column: {column_name}")
#                 try:
#                     db.execute(text(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}"))
#                     db.commit()
#                     print(f"✓ Added column: {column_name}")
#                 except Exception as e:
#                     print(f"✗ Error adding column {column_name}: {e}")
        
#         # Ensure admin user exists
#         admin_user = db.query(User).filter(User.username == "admin").first()
#         if not admin_user:
#             print("Creating admin user...")
#             admin_user = User(
#                 username="admin",
#                 role="admin",
#                 is_active=True,
#                 daily_message_count=0,
#                 last_interaction_data=datetime.utcnow()
#             )
#             db.add(admin_user)
#             db.commit()
#             print("✓ Admin user created")
#         else:
#             # Update admin user to ensure it has admin role
#             if admin_user.role != "admin":
#                 admin_user.role = "admin"
#                 db.commit()
#                 print("✓ Admin user role updated")
        
#         # Update any existing users that don't have the new fields set
#         users_without_data = db.query(User).filter(
#             User.last_interaction_data.is_(None)
#         ).all()
        
#         for user in users_without_data:
#             user.last_interaction_data = datetime.utcnow()
#             user.daily_message_count = user.daily_message_count or 0
        
#         if users_without_data:
#             db.commit()
#             print(f"✓ Updated {len(users_without_data)} users with missing data")
        
#         print("Database migration completed successfully!")
        
#     except Exception as e:
#         print(f"Error during migration: {e}")
#         db.rollback()
#     finally:
#         db.close()

# def verify_database_structure():
#     """Verify that all required tables and columns exist"""
#     db = SessionLocal()
    
#     try:
#         # Test basic database operations
#         users = db.query(User).all()
#         print(f"Database verification successful. Found {len(users)} users.")
        
#         # Test creating a test user (will be deleted)
#         test_user = User(
#             username="test_migration",
#             role="user",
#             is_active=True,
#             daily_message_count=0,
#             last_interaction_data=datetime.utcnow()
#         )
#         db.add(test_user)
#         db.commit()
        
#         # Delete test user
#         db.delete(test_user)
#         db.commit()
        
#         print("✓ Database structure verification passed")
        
#     except Exception as e:
#         print(f"✗ Database verification failed: {e}")
#         return False
#     finally:
#         db.close()
    
#     return True

# def backup_database():
#     """Create a backup of the current database"""
#     db_path = "users.db"
#     backup_path = f"users_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    
#     try:
#         if os.path.exists(db_path):
#             import shutil
#             shutil.copy2(db_path, backup_path)
#             print(f"✓ Database backed up to: {backup_path}")
#             return backup_path
#         else:
#             print("No existing database found to backup")
#             return None
#     except Exception as e:
#         print(f"✗ Failed to backup database: {e}")
#         return None

# def main():
#     """Main migration function"""
#     print("=== Telegram Bot Database Migration ===")
    
#     # Create backup
#     print("\n1. Creating database backup...")
#     backup_path = backup_database()
    
#     # Check and update database
#     print("\n2. Checking and updating database structure...")
#     check_and_update_database()
    
#     # Verify database
#     print("\n3. Verifying database structure...")
#     if verify_database_structure():
#         print("\n✅ Migration completed successfully!")
#         print("Your database is ready for the Telegram bot.")
        
#         if backup_path:
#             print(f"\n💾 Backup saved at: {backup_path}")
#             print("You can delete this backup file if everything works correctly.")
#     else:
#         print("\n❌ Migration failed!")
#         print("Please check the errors above and try again.")
        
#         if backup_path:
#             print(f"\n💾 Your original database backup is at: {backup_path}")

# if __name__ == "__main__":
#     main()
    # ---------------------------------------------------------------------------------------------------


    #!/usr/bin/env python3
"""
Database migration script for Telegram bot integration
This script ensures the database has all required columns and structure
"""

import sqlite3
import os
from datetime import datetime
from database2 import Base, engine, SessionLocal, User
from sqlalchemy import text

def check_and_update_database():
    """Check database structure and add missing columns if needed"""
    db_path = "users.db"
    
    print(f"Checking database structure at: {db_path}")
    
    # Create tables if they don't exist
    print("Creating tables if they don't exist...")
    Base.metadata.create_all(bind=engine)
    
    # Check for required columns and add them if missing
    db = SessionLocal()
    
    try:
        # Check if required columns exist
        required_columns = {
            'daily_message_count': 'INTEGER DEFAULT 0',
            'last_interaction_data': 'DATETIME',
            'deactivated_at': 'DATETIME'
        }
        
        # Get existing columns
        result = db.execute(text("PRAGMA table_info(users)"))
        existing_columns = [row[1] for row in result]
        
        print(f"Existing columns: {existing_columns}")
        
        # Add missing columns
        for column_name, column_type in required_columns.items():
            if column_name not in existing_columns:
                print(f"Adding missing column: {column_name}")
                try:
                    db.execute(text(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}"))
                    db.commit()
                    print(f"✓ Added column: {column_name}")
                except Exception as e:
                    print(f"✗ Error adding column {column_name}: {e}")
        
        # Update is_active default to 0 for all existing users (single device login requirement)
        print("Setting all users to is_active=0 for single device login...")
        try:
            db.execute(text("UPDATE users SET is_active = 0"))
            db.commit()
            print("✓ Set all users to is_active=0")
        except Exception as e:
            print(f"✗ Error updating is_active: {e}")
        
        # Ensure admin user exists
        admin_user = db.query(User).filter(User.username == "admin").first()
        if not admin_user:
            print("Creating admin user...")
            admin_user = User(
                username="admin",
                role="admin",
                is_active=False,  # Admin also starts inactive
                daily_message_count=0,
                last_interaction_data=datetime.utcnow()
            )
            db.add(admin_user)
            db.commit()
            print("✓ Admin user created")
        else:
            # Update admin user to ensure it has admin role and is_active=0
            if admin_user.role != "admin":
                admin_user.role = "admin"
            admin_user.is_active = False  # Ensure admin starts inactive too
            db.commit()
            print("✓ Admin user role updated and set inactive")
        
        # Update any existing users that don't have the new fields set
        users_without_data = db.query(User).filter(
            User.last_interaction_data.is_(None)
        ).all()
        
        for user in users_without_data:
            user.last_interaction_data = datetime.utcnow()
            user.daily_message_count = user.daily_message_count or 0
        
        if users_without_data:
            db.commit()
            print(f"✓ Updated {len(users_without_data)} users with missing data")
        
        print("Database migration completed successfully!")
        
    except Exception as e:
        print(f"Error during migration: {e}")
        db.rollback()
    finally:
        db.close()

def verify_database_structure():
    """Verify that all required tables and columns exist"""
    db = SessionLocal()
    
    try:
        # Test basic database operations
        users = db.query(User).all()
        print(f"Database verification successful. Found {len(users)} users.")
        
        # Test creating a test user (will be deleted)
        test_user = User(
            username="test_migration",
            role="user",
            is_active=True,
            daily_message_count=0,
            last_interaction_data=datetime.utcnow()
        )
        db.add(test_user)
        db.commit()
        
        # Delete test user
        db.delete(test_user)
        db.commit()
        
        print("✓ Database structure verification passed")
        
    except Exception as e:
        print(f"✗ Database verification failed: {e}")
        return False
    finally:
        db.close()
    
    return True

def backup_database():
    """Create a backup of the current database"""
    db_path = "users.db"
    backup_path = f"users_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    
    try:
        if os.path.exists(db_path):
            import shutil
            shutil.copy2(db_path, backup_path)
            print(f"✓ Database backed up to: {backup_path}")
            return backup_path
        else:
            print("No existing database found to backup")
            return None
    except Exception as e:
        print(f"✗ Failed to backup database: {e}")
        return None

def main():
    """Main migration function"""
    print("=== Telegram Bot Database Migration ===")
    
    # Create backup
    print("\n1. Creating database backup...")
    backup_path = backup_database()
    
    # Check and update database
    print("\n2. Checking and updating database structure...")
    check_and_update_database()
    
    # Verify database
    print("\n3. Verifying database structure...")
    if verify_database_structure():
        print("\n✅ Migration completed successfully!")
        print("Your database is ready for the Telegram bot.")
        
        if backup_path:
            print(f"\n💾 Backup saved at: {backup_path}")
            print("You can delete this backup file if everything works correctly.")
    else:
        print("\n❌ Migration failed!")
        print("Please check the errors above and try again.")
        
        if backup_path:
            print(f"\n💾 Your original database backup is at: {backup_path}")

if __name__ == "__main__":
    main()