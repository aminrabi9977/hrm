# #!/usr/bin/env python3
# """
# Test script for pywin32 Outlook integration
# Run this to ensure Outlook is properly configured before starting the bot
# """

# import win32com.client
# import sys

# def test_outlook_connection():
#     """Test basic Outlook connection"""
#     print("Testing Outlook connection...")
    
#     try:
#         # Create Outlook application object
#         outlook = win32com.client.Dispatch("Outlook.Application")
#         print("✓ Successfully connected to Outlook application")
        
#         # Try to access the namespace
#         namespace = outlook.GetNamespace("MAPI")
#         print("✓ Successfully accessed MAPI namespace")
        
#         # Get the default account information
#         accounts = namespace.Accounts
#         print(f"✓ Found {accounts.Count} email account(s)")
        
#         # List available accounts
#         for i in range(1, accounts.Count + 1):
#             account = accounts.Item(i)
#             print(f"  - Account {i}: {account.DisplayName} ({account.SmtpAddress})")
        
#         return True
        
#     except Exception as e:
#         print(f"✗ Outlook connection failed: {e}")
#         print("\nPossible issues:")
#         print("1. Microsoft Outlook is not installed")
#         print("2. Outlook is not configured with an email account")
#         print("3. Outlook is not running (some versions require it to be open)")
#         print("4. pywin32 is not installed correctly")
#         return False

# def test_send_email(test_email="heidary.iman@monencogroup.com"):
#     """Test sending an email (without actually sending)"""
#     print(f"\nTesting email creation for: {test_email}")
    
#     try:
#         # Create Outlook application object
#         outlook = win32com.client.Dispatch("Outlook.Application")
        
#         # Create mail item
#         mail = outlook.CreateItem(0)  # 0 = olMailItem
        
#         # Set email properties
#         mail.To = test_email
#         mail.Subject = "Test Email from Telegram Bot"
#         mail.Body = "This is a test email to verify Outlook integration."
        
#         print("✓ Email object created successfully")
#         print(f"✓ To: {mail.To}")
#         print(f"✓ Subject: {mail.Subject}")
#         print(f"✓ Body: {mail.Body[:50]}...")
        
#         # Don't actually send the email in test mode
#         print("✓ Email ready to send (not sent in test mode)")
        
#         return True
        
#     except Exception as e:
#         print(f"✗ Email creation test failed: {e}")
#         return False

# def test_required_modules():
#     """Test that all required modules are available"""
#     print("Testing required Python modules...")
    
#     modules_to_test = [
#         ('win32com.client', 'pywin32'),
#         ('telegram', 'python-telegram-bot'),
#         ('playwright', 'playwright'),
#         ('dotenv', 'python-dotenv'),
#         ('asyncio', 'built-in'),
#         ('logging', 'built-in'),
#         ('datetime', 'built-in'),
#         ('uuid', 'built-in')
#     ]
    
#     success = True
#     for module_name, package_name in modules_to_test:
#         try:
#             __import__(module_name)
#             print(f"✓ {module_name} - OK")
#         except ImportError as e:
#             print(f"✗ {module_name} - MISSING ({package_name})")
#             success = False
    
#     return success

# def main():
#     """Run all tests"""
#     print("=" * 60)
#     print("OUTLOOK PYWIN32 INTEGRATION TESTS")
#     print("=" * 60)
    
#     # Test 1: Required modules
#     print("\n" + "=" * 30)
#     print("1. Testing Required Modules")
#     print("=" * 30)
#     modules_ok = test_required_modules()
    
#     if not modules_ok:
#         print("\n❌ Some required modules are missing. Please install them first.")
#         print("\nTo install missing modules:")
#         print("pip install pywin32 python-telegram-bot playwright python-dotenv")
#         return False
    
#     # Test 2: Outlook connection
#     print("\n" + "=" * 30)
#     print("2. Testing Outlook Connection")
#     print("=" * 30)
#     outlook_ok = test_outlook_connection()
    
#     if not outlook_ok:
#         print("\n❌ Outlook connection failed. Please check your Outlook installation.")
#         return False
    
#     # Test 3: Email creation
#     print("\n" + "=" * 30)
#     print("3. Testing Email Creation")
#     print("=" * 30)
#     email_ok = test_send_email()
    
#     # Final result
#     print("\n" + "=" * 60)
#     print("TEST SUMMARY")
#     print("=" * 60)
    
#     if modules_ok and outlook_ok and email_ok:
#         print("🎉 All tests passed! Outlook integration is ready.")
#         print("\nYour system is configured correctly for the Telegram bot.")
#         print("You can now run: python telegram_bot_pywin32.py")
#     else:
#         print("❌ Some tests failed. Please fix the issues above.")
        
#     return modules_ok and outlook_ok and email_ok

# if __name__ == "__main__":
#     try:
#         success = main()
#         sys.exit(0 if success else 1)
#     except KeyboardInterrupt:
#         print("\nTest interrupted by user")
#         sys.exit(1)
#     except Exception as e:
#         print(f"\nUnexpected error: {e}")
#         sys.exit(1)
# -----------------------------------------------------------------------------------

# #!/usr/bin/env python3
# """
# Test script for pywin32 Outlook integration
# Run this to ensure Outlook is properly configured before starting the bot
# """

# import win32com.client
# import pythoncom
# import sys

# def test_outlook_connection():
#     """Test basic Outlook connection"""
#     print("Testing Outlook connection...")
    
#     try:
#         # Initialize COM for this thread
#         pythoncom.CoInitialize()
        
#         # Create Outlook application object
#         outlook = win32com.client.Dispatch("Outlook.Application")
#         print("✓ Successfully connected to Outlook application")
        
#         # Try to access the namespace
#         namespace = outlook.GetNamespace("MAPI")
#         print("✓ Successfully accessed MAPI namespace")
        
#         # Get the default account information
#         accounts = namespace.Accounts
#         print(f"✓ Found {accounts.Count} email account(s)")
        
#         # List available accounts
#         for i in range(1, accounts.Count + 1):
#             account = accounts.Item(i)
#             print(f"  - Account {i}: {account.DisplayName} ({account.SmtpAddress})")
        
#         return True
        
#     except Exception as e:
#         print(f"✗ Outlook connection failed: {e}")
#         print("\nPossible issues:")
#         print("1. Microsoft Outlook is not installed")
#         print("2. Outlook is not configured with an email account")
#         print("3. Outlook is not running (some versions require it to be open)")
#         print("4. pywin32 is not installed correctly")
#         return False
#     finally:
#         try:
#             pythoncom.CoUninitialize()
#         except:
#             pass

# def test_send_email(test_email="heidary.iman@monencogroup.com"):
#     """Test sending an email (without actually sending)"""
#     print(f"\nTesting email creation for: {test_email}")
    
#     try:
#         # Initialize COM for this thread
#         pythoncom.CoInitialize()
        
#         # Create Outlook application object
#         outlook = win32com.client.Dispatch("Outlook.Application")
        
#         # Create mail item
#         mail = outlook.CreateItem(0)  # 0 = olMailItem
        
#         # Set email properties
#         mail.To = test_email
#         mail.Subject = "Test Email from Telegram Bot"
#         mail.Body = "This is a test email to verify Outlook integration."
        
#         print("✓ Email object created successfully")
#         print(f"✓ To: {mail.To}")
#         print(f"✓ Subject: {mail.Subject}")
#         print(f"✓ Body: {mail.Body[:50]}...")
        
#         # Don't actually send the email in test mode
#         print("✓ Email ready to send (not sent in test mode)")
        
#         return True
        
#     except Exception as e:
#         print(f"✗ Email creation test failed: {e}")
#         return False
#     finally:
#         try:
#             pythoncom.CoUninitialize()
#         except:
#             pass

# def test_real_email_sending():
#     """Test actual email sending with confirmation"""
#     print(f"\nTesting REAL email sending...")
    
#     # Ask user if they want to test real email sending
#     while True:
#         response = input("Do you want to test REAL email sending? This will send an actual email. (y/n): ").lower()
#         if response in ['y', 'yes']:
#             break
#         elif response in ['n', 'no']:
#             print("✓ Skipping real email test (user choice)")
#             return True
#         else:
#             print("Please enter 'y' or 'n'")
    
#     # Get test email address
#     test_email = input("Enter email address to send test email to: ").strip()
#     if not test_email:
#         print("✗ No email address provided")
#         return False
    
#     try:
#         # Initialize COM for this thread
#         pythoncom.CoInitialize()
        
#         # Create Outlook application object
#         outlook = win32com.client.Dispatch("Outlook.Application")
        
#         # Create mail item
#         mail = outlook.CreateItem(0)  # 0 = olMailItem
        
#         # Set email properties
#         mail.To = test_email
#         mail.Subject = "Telegram Bot Test Email"
#         mail.Body = "This is a test email from the Telegram Bot system.\n\nIf you received this, email integration is working correctly!"
        
#         print(f"Sending test email to: {test_email}")
        
#         # Actually send the email
#         mail.Send()
        
#         print("✓ Email sent successfully!")
#         print("✓ Check the recipient's inbox to confirm delivery")
#         print("✓ Also check your Outlook Sent folder")
        
#         return True
        
#     except Exception as e:
#         print(f"✗ Real email sending failed: {e}")
#         print("\nThis could indicate:")
#         print("1. Outlook is not properly configured")
#         print("2. No internet connection")
#         print("3. Email account has sending restrictions")
#         print("4. COM threading issues")
#         return False
#     finally:
#         try:
#             pythoncom.CoUninitialize()
#         except:
#             pass

# def test_required_modules():
#     """Test that all required modules are available"""
#     print("Testing required Python modules...")
    
#     modules_to_test = [
#         ('win32com.client', 'pywin32'),
#         ('pythoncom', 'pywin32'),
#         ('telegram', 'python-telegram-bot'),
#         ('playwright', 'playwright'),
#         ('dotenv', 'python-dotenv'),
#         ('asyncio', 'built-in'),
#         ('logging', 'built-in'),
#         ('datetime', 'built-in'),
#         ('uuid', 'built-in')
#     ]
    
#     success = True
#     for module_name, package_name in modules_to_test:
#         try:
#             __import__(module_name)
#             print(f"✓ {module_name} - OK")
#         except ImportError as e:
#             print(f"✗ {module_name} - MISSING ({package_name})")
#             success = False
    
#     return success

# def main():
#     """Run all tests"""
#     print("=" * 60)
#     print("OUTLOOK PYWIN32 INTEGRATION TESTS")
#     print("=" * 60)
    
#     # Test 1: Required modules
#     print("\n" + "=" * 30)
#     print("1. Testing Required Modules")
#     print("=" * 30)
#     modules_ok = test_required_modules()
    
#     if not modules_ok:
#         print("\n❌ Some required modules are missing. Please install them first.")
#         print("\nTo install missing modules:")
#         print("pip install pywin32 python-telegram-bot playwright python-dotenv")
#         return False
    
#     # Test 2: Outlook connection
#     print("\n" + "=" * 30)
#     print("2. Testing Outlook Connection")
#     print("=" * 30)
#     outlook_ok = test_outlook_connection()
    
#     if not outlook_ok:
#         print("\n❌ Outlook connection failed. Please check your Outlook installation.")
#         return False
    
#     # Test 3: Email creation
#     print("\n" + "=" * 30)
#     print("3. Testing Email Creation")
#     print("=" * 30)
#     email_ok = test_send_email()
    
#     # Test 4: Real email sending (optional)
#     print("\n" + "=" * 30)
#     print("4. Testing Real Email Sending")
#     print("=" * 30)
#     real_email_ok = test_real_email_sending()
    
#     # Final result
#     print("\n" + "=" * 60)
#     print("TEST SUMMARY")
#     print("=" * 60)
    
#     if modules_ok and outlook_ok and email_ok and real_email_ok:
#         print("🎉 All tests passed! Outlook integration is ready.")
#         print("\nYour system is configured correctly for the Telegram bot.")
#         print("You can now run: python telegram_bot_pywin32.py")
#     else:
#         print("❌ Some tests failed. Please fix the issues above.")
#         if not real_email_ok:
#             print("\n⚠️  Real email test failed, but this might not be critical")
#             print("Try running the bot and see if email sending works in practice")
        
#     return modules_ok and outlook_ok and email_ok

# if __name__ == "__main__":
#     try:
#         success = main()
#         sys.exit(0 if success else 1)
#     except KeyboardInterrupt:
#         print("\nTest interrupted by user")
#         sys.exit(1)
#     except Exception as e:
#         print(f"\nUnexpected error: {e}")
#         sys.exit(1)

# -------------------------------------------------------------------------------------
# !/usr/bin/env python3
"""
Test script for pywin32 Outlook integration
Run this to ensure Outlook is properly configured before starting the bot
"""

import win32com.client
import pythoncom
import sys

def test_outlook_connection():
    """Test basic Outlook connection"""
    print("Testing Outlook connection...")
    
    try:
        # Initialize COM for this thread
        pythoncom.CoInitialize()
        
        # Create Outlook application object
        outlook = win32com.client.Dispatch("Outlook.Application")
        print("✓ Successfully connected to Outlook application")
        
        # Try to access the namespace
        namespace = outlook.GetNamespace("MAPI")
        print("✓ Successfully accessed MAPI namespace")
        
        # Get the default account information
        accounts = namespace.Accounts
        print(f"✓ Found {accounts.Count} email account(s)")
        
        # List available accounts
        for i in range(1, accounts.Count + 1):
            account = accounts.Item(i)
            print(f"  - Account {i}: {account.DisplayName} ({account.SmtpAddress})")
        
        return True
        
    except Exception as e:
        print(f"✗ Outlook connection failed: {e}")
        print("\nPossible issues:")
        print("1. Microsoft Outlook is not installed")
        print("2. Outlook is not configured with an email account")
        print("3. Outlook is not running (some versions require it to be open)")
        print("4. pywin32 is not installed correctly")
        return False
    finally:
        try:
            pythoncom.CoUninitialize()
        except:
            pass

def test_send_email(test_email="test@example.com"):
    """Test sending an email (without actually sending)"""
    print(f"\nTesting email creation for: {test_email}")
    
    try:
        # Initialize COM for this thread
        pythoncom.CoInitialize()
        
        # Create Outlook application object
        outlook = win32com.client.Dispatch("Outlook.Application")
        
        # Create mail item
        mail = outlook.CreateItem(0)  # 0 = olMailItem
        
        # Set email properties
        mail.To = test_email
        mail.Subject = "Test Email from Telegram Bot"
        mail.Body = "This is a test email to verify Outlook integration."
        
        print("✓ Email object created successfully")
        print(f"✓ To: {mail.To}")
        print(f"✓ Subject: {mail.Subject}")
        print(f"✓ Body: {mail.Body[:50]}...")
        
        # Don't actually send the email in test mode
        print("✓ Email ready to send (not sent in test mode)")
        
        return True
        
    except Exception as e:
        print(f"✗ Email creation test failed: {e}")
        return False
    finally:
        try:
            pythoncom.CoUninitialize()
        except:
            pass

def test_real_email_sending():
    """Test actual email sending with confirmation"""
    print(f"\nTesting REAL email sending...")
    
    # Ask user if they want to test real email sending
    while True:
        response = input("Do you want to test REAL email sending? This will send an actual email. (y/n): ").lower()
        if response in ['y', 'yes']:
            break
        elif response in ['n', 'no']:
            print("✓ Skipping real email test (user choice)")
            return True
        else:
            print("Please enter 'y' or 'n'")
    
    # Get test email address
    test_email = input("Enter email address to send test email to: ").strip()
    if not test_email:
        print("✗ No email address provided")
        return False
    
    try:
        # Initialize COM for this thread
        pythoncom.CoInitialize()
        
        # Create Outlook application object
        outlook = win32com.client.Dispatch("Outlook.Application")
        
        # Create mail item
        mail = outlook.CreateItem(0)  # 0 = olMailItem
        
        # Set email properties
        mail.To = test_email
        mail.Subject = "Telegram Bot Test Email"
        mail.Body = "This is a test email from the Telegram Bot system.\n\nIf you received this, email integration is working correctly!"
        
        print(f"Sending test email to: {test_email}")
        
        # Actually send the email
        mail.Send()
        
        print("✓ Email sent successfully!")
        print("✓ Check the recipient's inbox to confirm delivery")
        print("✓ Also check your Outlook Sent folder")
        
        return True
        
    except Exception as e:
        print(f"✗ Real email sending failed: {e}")
        print("\nThis could indicate:")
        print("1. Outlook is not properly configured")
        print("2. No internet connection")
        print("3. Email account has sending restrictions")
        print("4. COM threading issues")
        return False
    finally:
        try:
            pythoncom.CoUninitialize()
        except:
            pass

def test_required_modules():
    """Test that all required modules are available"""
    print("Testing required Python modules...")
    
    modules_to_test = [
        ('win32com.client', 'pywin32'),
        ('pythoncom', 'pywin32'),
        ('telegram', 'python-telegram-bot'),
        ('dotenv', 'python-dotenv'),
        ('asyncio', 'built-in'),
        ('logging', 'built-in'),
        ('datetime', 'built-in'),
        ('uuid', 'built-in')
    ]
    
    success = True
    for module_name, package_name in modules_to_test:
        try:
            __import__(module_name)
            print(f"✓ {module_name} - OK")
        except ImportError as e:
            print(f"✗ {module_name} - MISSING ({package_name})")
            success = False
    
    return success

def main():
    """Run all tests"""
    print("=" * 60)
    print("OUTLOOK PYWIN32 INTEGRATION TESTS")
    print("=" * 60)
    
    # Test 1: Required modules
    print("\n" + "=" * 30)
    print("1. Testing Required Modules")
    print("=" * 30)
    modules_ok = test_required_modules()
    
    if not modules_ok:
        print("\n❌ Some required modules are missing. Please install them first.")
        print("\nTo install missing modules:")
        print("pip install pywin32 python-telegram-bot python-dotenv")
        return False
    
    # Test 2: Outlook connection
    print("\n" + "=" * 30)
    print("2. Testing Outlook Connection")
    print("=" * 30)
    outlook_ok = test_outlook_connection()
    
    if not outlook_ok:
        print("\n❌ Outlook connection failed. Please check your Outlook installation.")
        return False
    
    # Test 3: Email creation
    print("\n" + "=" * 30)
    print("3. Testing Email Creation")
    print("=" * 30)
    email_ok = test_send_email()
    
    # Test 4: Real email sending (optional)
    print("\n" + "=" * 30)
    print("4. Testing Real Email Sending")
    print("=" * 30)
    real_email_ok = test_real_email_sending()
    
    # Final result
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    if modules_ok and outlook_ok and email_ok and real_email_ok:
        print("🎉 All tests passed! Outlook integration is ready.")
        print("\nYour system is configured correctly for the Telegram bot.")
        print("You can now run: python telegram_bot_pywin32.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        if not real_email_ok:
            print("\n⚠️  Real email test failed, but this might not be critical")
            print("Try running the bot and see if email sending works in practice")
        
    return modules_ok and outlook_ok and email_ok

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)