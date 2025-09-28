# import asyncio
# import logging
# import os
# import random
# import time
# from datetime import datetime, timedelta
# from typing import Dict, Optional
# import uuid
# from dotenv import load_dotenv

# # Windows-specific imports for Outlook
# import win32com.client

# from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
# from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
# from playwright.async_api import async_playwright
# from sqlalchemy.orm import Session

# from database2 import SessionLocal, User
# from main7 import get_answer

# # Load environment variables
# load_dotenv()

# # Configure logging
# logging.basicConfig(
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#     level=logging.INFO
# )
# logger = logging.getLogger(__name__)

# # Configuration from environment variables
# BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
# SESSION_TIMEOUT_MINUTES = int(os.getenv("SESSION_TIMEOUT_MINUTES", "20"))
# MAX_LOGIN_ATTEMPTS = int(os.getenv("MAX_LOGIN_ATTEMPTS", "3"))

# # Validate required environment variables
# if not BOT_TOKEN:
#     raise ValueError("TELEGRAM_BOT_TOKEN must be set in environment variables")

# # User session states
# class UserState:
#     START = "start"
#     PANEL_SELECTION = "panel_selection"
#     USERNAME_INPUT = "username_input"
#     PASSWORD_INPUT = "password_input"
#     AUTHENTICATING = "authenticating"
#     EMAIL_CODE_INPUT = "email_code_input"
#     AUTHENTICATED = "authenticated"

# # Global user sessions management
# user_sessions = {}  # user_id -> session_info
# user_states = {}    # user_id -> current_state
# login_attempts = {} # user_id -> {"username_attempts": int, "email_attempts": int}

# class TelegramBotSession:
#     def __init__(self, user_id: int):
#         self.user_id = user_id
#         self.username = None
#         self.email_code = None
#         self.session_id = str(uuid.uuid4())
#         self.db_user_id = None
#         self.last_activity = datetime.now()
#         self.authenticated_at = None

# def get_db():
#     return SessionLocal()

# async def cleanup_inactive_sessions():
#     """Clean up sessions that have been inactive for more than configured timeout"""
#     current_time = datetime.now()
#     timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
#     inactive_users = []
    
#     for user_id, session in user_sessions.items():
#         if session.authenticated_at and (current_time - session.last_activity).total_seconds() > timeout_seconds:
#             inactive_users.append(user_id)
    
#     for user_id in inactive_users:
#         if user_id in user_sessions:
#             del user_sessions[user_id]
#         if user_id in user_states:
#             del user_states[user_id]
#         if user_id in login_attempts:
#             del login_attempts[user_id]
#         logger.info(f"Cleaned up inactive session for user {user_id}")

# def send_email_code_outlook(email: str, code: str) -> bool:
#     """Send verification code using local Outlook application via pywin32"""
#     try:
#         # Create Outlook application object
#         outlook = win32com.client.Dispatch("Outlook.Application")
        
#         # Create mail item
#         mail = outlook.CreateItem(0)  # 0 = olMailItem
        
#         # Set email properties
#         mail.To = email
#         mail.Subject = "کد ورود به تلگرام"
#         mail.Body = f"کد ورود به تلگرام: {code}"
        
#         # Send the email
#         mail.Send()
        
#         logger.info(f"Email sent successfully to {email} via Outlook")
#         return True
        
#     except Exception as e:
#         logger.error(f"Failed to send email via Outlook to {email}: {e}")
#         return False

# async def send_email_code(email: str, code: str) -> bool:
#     """Async wrapper for sending email code"""
#     # Run the synchronous Outlook function in a thread to avoid blocking
#     loop = asyncio.get_event_loop()
#     return await loop.run_in_executor(None, send_email_code_outlook, email, code)

# async def authenticate_with_website(username: str, password: str) -> bool:
#     """Authenticate user with the company website using Playwright"""
#     try:
#         async with async_playwright() as p:
#             browser = await p.chromium.launch(headless=False)
#             context = await browser.new_context()
#             page = await context.new_page()
            
#             # Set timeout for page operations
#             page.set_default_timeout(15000)  # 15 seconds
            
#             # Navigate to login page
#             await page.goto("https://emonenco.monencogroup.com/")
            
#             # Wait for login form to be visible
#             await page.wait_for_selector("#txt_UserName", timeout=10000)
            
#             # Fill username
#             await page.fill("#txt_UserName", username)
            
#             # Fill password
#             await page.fill("#txt_PassWord", password)
            
#             # Click login button
#             await page.click("#btn_Login")
            
#             # Wait for navigation or error
#             await page.wait_for_timeout(5000)  # Wait 5 seconds
            
#             # Check if login was successful
#             current_url = page.url
#             page_content = await page.content()
            
#             await browser.close()
            
#             # Check for success indicators
#             success_indicators = [
#                 "logon.aspx" not in current_url.lower(),
#                 "خطا" not in page_content,
#                 "نادرست" not in page_content,
#                 "error" not in page_content.lower()
#             ]
            
#             is_successful = any(success_indicators)
#             logger.info(f"Website authentication for {username}: {'Success' if is_successful else 'Failed'}")
#             return is_successful
            
#     except Exception as e:
#         logger.error(f"Website authentication error for {username}: {e}")
#         return False

# async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle /start command"""
#     user_id = update.effective_user.id
#     logger.info(f"User {user_id} started the bot")
    
#     # Clean up any existing session
#     cleanup_user_session(user_id)
    
#     # Initialize new session
#     user_sessions[user_id] = TelegramBotSession(user_id)
#     user_states[user_id] = UserState.PANEL_SELECTION
#     login_attempts[user_id] = {"username_attempts": 0, "email_attempts": 0}
    
#     # Send welcome message
#     welcome_text = "من دستیار هوشمند منابع انسانی موننکو هستم. برای ارتباط با من ابتدا باید به سیستم ورود کنید:"
    
#     keyboard = [
#         [InlineKeyboardButton("پنل کارمندان", callback_data="employee_panel")],
#         [InlineKeyboardButton("پنل مشتریان", callback_data="customer_panel")]
#     ]
#     reply_markup = InlineKeyboardMarkup(keyboard)
    
#     await update.message.reply_text(welcome_text, reply_markup=reply_markup)

# def cleanup_user_session(user_id: int):
#     """Clean up all session data for a specific user"""
#     if user_id in user_sessions:
#         del user_sessions[user_id]
#     if user_id in user_states:
#         del user_states[user_id]
#     if user_id in login_attempts:
#         del login_attempts[user_id]

# async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle button callbacks"""
#     query = update.callback_query
#     user_id = query.from_user.id
#     data = query.data
    
#     await query.answer()
#     logger.info(f"User {user_id} clicked button: {data}")
    
#     if data == "employee_panel":
#         if user_id not in user_sessions:
#             await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً /start را بزنید.")
#             return
#         user_states[user_id] = UserState.USERNAME_INPUT
#         await query.edit_message_text("نام کاربری را وارد کنید:")
        
#     elif data == "customer_panel":
#         keyboard = [[InlineKeyboardButton("بازگشت", callback_data="back_to_start")]]
#         reply_markup = InlineKeyboardMarkup(keyboard)
#         await query.edit_message_text(
#             "این پنل در حال حاضر در دسترس نیست.",
#             reply_markup=reply_markup
#         )
        
#     elif data == "back_to_start":
#         await start_command_inline(query, context)
        
#     elif data == "resend_code":
#         await resend_email_code(query, context)
        
#     elif data == "new_chat":
#         await new_chat(query, context)
        
#     elif data == "logout":
#         await logout(query, context)

# async def start_command_inline(query, context):
#     """Restart the bot flow from inline button"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} restarting from inline button")
    
#     # Reset session
#     cleanup_user_session(user_id)
    
#     user_sessions[user_id] = TelegramBotSession(user_id)
#     user_states[user_id] = UserState.PANEL_SELECTION
#     login_attempts[user_id] = {"username_attempts": 0, "email_attempts": 0}
    
#     welcome_text = "من دستیار هوشمند منابع انسانی موننکو هستم. برای ارتباط با من ابتدا باید به سیستم ورود کنید:"
    
#     keyboard = [
#         [InlineKeyboardButton("پنل کارمندان", callback_data="employee_panel")],
#         [InlineKeyboardButton("پنل مشتریان", callback_data="customer_panel")]
#     ]
#     reply_markup = InlineKeyboardMarkup(keyboard)
    
#     await query.edit_message_text(welcome_text, reply_markup=reply_markup)

# async def resend_email_code(query, context):
#     """Resend email verification code"""
#     user_id = query.from_user.id
    
#     if user_id not in user_sessions:
#         await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً دوباره شروع کنید.")
#         return
    
#     session = user_sessions[user_id]
    
#     # Generate new code
#     code = ''.join([str(random.randint(1, 9)) for _ in range(5)])
#     session.email_code = code
    
#     # Reset email attempts for resend
#     login_attempts[user_id]["email_attempts"] = 0
    
#     # Send email
#     email = f"{session.username}@monencogroup.com"
#     if await send_email_code(email, code):
#         await query.edit_message_text("کد ارسالی به ایمیلتان را وارد کنید:")
#         user_states[user_id] = UserState.EMAIL_CODE_INPUT
#     else:
#         await query.edit_message_text("خطا در ارسال ایمیل. لطفاً دوباره تلاش کنید.")

# async def new_chat(query, context):
#     """Start new chat session"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} starting new chat")
    
#     if user_id in user_sessions:
#         # Generate new session ID for chat history
#         user_sessions[user_id].session_id = str(uuid.uuid4())
#         user_sessions[user_id].last_activity = datetime.now()
    
#     await query.edit_message_text("چطور میتونم کمکتون کنم؟")
#     user_states[user_id] = UserState.AUTHENTICATED

# async def logout(query, context):
#     """Logout user"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} logging out")
    
#     # Clean up session
#     cleanup_user_session(user_id)
    
#     await start_command_inline(query, context)

# async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle all text messages based on user state"""
#     user_id = update.effective_user.id
#     message_text = update.message.text
    
#     # Clean up inactive sessions
#     await cleanup_inactive_sessions()
    
#     # Check if user has active session
#     if user_id not in user_sessions or user_id not in user_states:
#         await update.message.reply_text("لطفاً ابتدا /start را بزنید.")
#         return
    
#     # Check for session timeout
#     session = user_sessions[user_id]
#     if session.authenticated_at:
#         timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
#         if (datetime.now() - session.last_activity).total_seconds() > timeout_seconds:
#             # Session expired
#             await update.message.reply_text(f"فرصت استفاده از ربات {SESSION_TIMEOUT_MINUTES} دقیقه است. در صورت استفاده مجدد باید دوباره ورود کنی.")
#             await start_command(update, context)
#             return
    
#     state = user_states[user_id]
    
#     try:
#         if state == UserState.USERNAME_INPUT:
#             await handle_username_input(update, context)
#         elif state == UserState.PASSWORD_INPUT:
#             await handle_password_input(update, context)
#         elif state == UserState.EMAIL_CODE_INPUT:
#             await handle_email_code_input(update, context)
#         elif state == UserState.AUTHENTICATED:
#             await handle_chat_message(update, context)
#     except Exception as e:
#         logger.error(f"Error handling message for user {user_id}: {e}")
#         await update.message.reply_text("خطایی رخ داد. لطفاً دوباره تلاش کنید یا /start را بزنید.")

# async def handle_username_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle username input"""
#     user_id = update.effective_user.id
#     username = update.message.text.strip()
    
#     # Validate username contains '.'
#     if '.' not in username:
#         await update.message.reply_text("نام کاربری نادرست است!\nنام کاربری را وارد کنید:")
#         return
    
#     # Store username
#     user_sessions[user_id].username = username
#     user_states[user_id] = UserState.PASSWORD_INPUT
    
#     await update.message.reply_text("رمز عبور را وارد کنید:")

# async def handle_password_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle password input"""
#     user_id = update.effective_user.id
#     password = update.message.text.strip()
    
#     session = user_sessions[user_id]
    
#     # Delete the password message for security
#     try:
#         await update.message.delete()
#     except Exception as e:
#         logger.warning(f"Could not delete password message: {e}")
    
#     # Show authentication in progress
#     auth_msg = await context.bot.send_message(
#         chat_id=user_id,
#         text="در حال اعتبارسنجی احراز هویت 🔍"
#     )
    
#     # Authenticate with website
#     is_authenticated = await authenticate_with_website(session.username, password)
    
#     if is_authenticated:
#         # Check if user exists in database, create if not
#         db = get_db()
#         try:
#             user_record = db.query(User).filter(User.username == session.username).first()
#             if not user_record:
#                 # Create new user
#                 user_record = User(
#                     username=session.username,
#                     role="user",
#                     is_active=True,
#                     last_interaction_data=datetime.utcnow()
#                 )
#                 db.add(user_record)
#                 db.commit()
#                 db.refresh(user_record)
#                 logger.info(f"Created new user: {session.username}")
            
#             session.db_user_id = user_record.id
            
#             # Generate email verification code
#             code = ''.join([str(random.randint(1, 9)) for _ in range(5)])
#             session.email_code = code
            
#             # Send verification email using local Outlook
#             email = f"{session.username}@monencogroup.com"
#             if await send_email_code(email, code):
#                 await auth_msg.edit_text("فرآیند احراز هویت با موفقیت انجام شد.\nکد ارسالی به ایمیلتان را وارد کنید:")
#                 user_states[user_id] = UserState.EMAIL_CODE_INPUT
#             else:
#                 await auth_msg.edit_text("خطا در ارسال ایمیل تایید. لطفاً دوباره تلاش کنید.")
#                 user_states[user_id] = UserState.USERNAME_INPUT
#                 await context.bot.send_message(user_id, "نام کاربری را وارد کنید:")
#         except Exception as e:
#             logger.error(f"Database error during authentication: {e}")
#             await auth_msg.edit_text("خطا در پردازش. لطفاً دوباره تلاش کنید.")
#         finally:
#             db.close()
#     else:
#         # Authentication failed
#         login_attempts[user_id]["username_attempts"] += 1
        
#         if login_attempts[user_id]["username_attempts"] >= MAX_LOGIN_ATTEMPTS:
#             await auth_msg.edit_text("حساب کاربری شما قفل شد. با کارشناس فناوری اطلاعات تماس حاصل فرمایید.")
#             cleanup_user_session(user_id)
#         else:
#             await auth_msg.edit_text("نام کاربری یا رمز عبور نادرست است.")
#             user_states[user_id] = UserState.USERNAME_INPUT
#             await context.bot.send_message(user_id, "نام کاربری را وارد کنید:")

# async def handle_email_code_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle email verification code input"""
#     user_id = update.effective_user.id
#     input_code = update.message.text.strip()
    
#     session = user_sessions[user_id]
    
#     if input_code == session.email_code:
#         # Code is correct
#         session.authenticated_at = datetime.now()
#         session.last_activity = datetime.now()
#         user_states[user_id] = UserState.AUTHENTICATED
        
#         logger.info(f"User {user_id} ({session.username}) successfully authenticated")
#         await update.message.reply_text("اعتبارسنجی با موفقیت انجام شد.\nچطور میتونم کمکتون کنم؟")
#     else:
#         # Code is incorrect
#         login_attempts[user_id]["email_attempts"] += 1
        
#         if login_attempts[user_id]["email_attempts"] >= MAX_LOGIN_ATTEMPTS:
#             await update.message.reply_text("شما بیش از 3 بار کد را اشتباه وارد کرده اید. مجدداً باید وارد سیستم شوید.")
#             await start_command(update, context)
#         else:
#             keyboard = [[InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")]]
#             reply_markup = InlineKeyboardMarkup(keyboard)
#             await update.message.reply_text(
#                 "کد وارد شده نادرست است.",
#                 reply_markup=reply_markup
#             )

# async def handle_chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle chat messages with AI after authentication"""
#     user_id = update.effective_user.id
#     message_text = update.message.text.strip()
    
#     session = user_sessions[user_id]
#     session.last_activity = datetime.now()
    
#     logger.info(f"User {user_id} sent message: {message_text[:50]}...")
    
#     try:
#         # Show typing indicator
#         await context.bot.send_chat_action(chat_id=user_id, action="typing")
        
#         # Get AI response using existing RAG system
#         response = get_answer(message_text, session.session_id, session.db_user_id)
        
#         # Create buttons for each response
#         keyboard = [
#             [InlineKeyboardButton("گفتگوی جدید", callback_data="new_chat"),
#              InlineKeyboardButton("خروج از حساب کاربری", callback_data="logout")]
#         ]
#         reply_markup = InlineKeyboardMarkup(keyboard)
        
#         await update.message.reply_text(response, reply_markup=reply_markup)
        
#     except Exception as e:
#         logger.error(f"Error getting AI response for user {user_id}: {e}")
#         await update.message.reply_text("خطایی در پردازش درخواست شما رخ داد. لطفاً دوباره تلاش کنید.")

# async def periodic_cleanup():
#     """Periodically clean up inactive sessions"""
#     while True:
#         try:
#             await cleanup_inactive_sessions()
#         except Exception as e:
#             logger.error(f"Error in periodic cleanup: {e}")
#         await asyncio.sleep(300)  # Run every 5 minutes

# async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle errors"""
#     logger.error(f"Update {update} caused error {context.error}")

# def test_outlook_connection():
#     """Test if Outlook is available and working"""
#     try:
#         outlook = win32com.client.Dispatch("Outlook.Application")
#         logger.info("✓ Outlook connection test successful")
#         return True
#     except Exception as e:
#         logger.error(f"✗ Outlook connection test failed: {e}")
#         return False

# def main():
#     """Start the bot"""
#     logger.info("Initializing Telegram bot...")
    
#     # Test Outlook connection first
#     if not test_outlook_connection():
#         logger.error("Outlook is not available. Please ensure Microsoft Outlook is installed and configured.")
#         return
    
#     # Validate configuration
#     if not BOT_TOKEN:
#         logger.error("Missing required configuration. Check TELEGRAM_BOT_TOKEN environment variable.")
#         return
    
#     # Create application
#     app = Application.builder().token(BOT_TOKEN).build()
    
#     # Add handlers
#     app.add_handler(CommandHandler("start", start_command))
#     app.add_handler(CallbackQueryHandler(button_callback))
#     app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
#     # Add error handler
#     app.add_error_handler(error_handler)
    
#     # Start periodic cleanup task in the background
#     loop = asyncio.get_event_loop()
#     loop.create_task(periodic_cleanup())
    
#     # Start the bot
#     logger.info("Starting Telegram bot with Outlook integration...")
#     app.run_polling()

# if __name__ == "__main__":
#     main()

# --------------------------------------------------------------------------------------------------

# import asyncio
# import logging
# import os
# import random
# import time
# from datetime import datetime, timedelta
# from typing import Dict, Optional
# import uuid
# from dotenv import load_dotenv

# # Windows-specific imports for Outlook
# import win32com.client
# import pythoncom

# from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
# from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
# from playwright.async_api import async_playwright
# from sqlalchemy.orm import Session

# from database2 import SessionLocal, User
# from main7 import get_answer

# # Load environment variables
# load_dotenv()

# # Configure logging
# logging.basicConfig(
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#     level=logging.INFO
# )
# logger = logging.getLogger(__name__)

# # Configuration from environment variables
# BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
# SESSION_TIMEOUT_MINUTES = int(os.getenv("SESSION_TIMEOUT_MINUTES", "20"))
# MAX_LOGIN_ATTEMPTS = int(os.getenv("MAX_LOGIN_ATTEMPTS", "3"))

# # Validate required environment variables
# if not BOT_TOKEN:
#     raise ValueError("TELEGRAM_BOT_TOKEN must be set in environment variables")

# # User session states
# class UserState:
#     START = "start"
#     PANEL_SELECTION = "panel_selection"
#     USERNAME_INPUT = "username_input"
#     PASSWORD_INPUT = "password_input"
#     AUTHENTICATING = "authenticating"
#     EMAIL_CODE_INPUT = "email_code_input"
#     AUTHENTICATED = "authenticated"

# # Global user sessions management
# user_sessions = {}  # user_id -> session_info
# user_states = {}    # user_id -> current_state
# login_attempts = {} # user_id -> {"username_attempts": int, "email_attempts": int}

# class TelegramBotSession:
#     def __init__(self, user_id: int):
#         self.user_id = user_id
#         self.username = None
#         self.email_code = None
#         self.session_id = str(uuid.uuid4())
#         self.db_user_id = None
#         self.last_activity = datetime.now()
#         self.authenticated_at = None

# def get_db():
#     return SessionLocal()

# async def cleanup_inactive_sessions():
#     """Clean up sessions that have been inactive for more than configured timeout"""
#     current_time = datetime.now()
#     timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
#     inactive_users = []
    
#     for user_id, session in user_sessions.items():
#         if session.authenticated_at and (current_time - session.last_activity).total_seconds() > timeout_seconds:
#             inactive_users.append(user_id)
    
#     for user_id in inactive_users:
#         if user_id in user_sessions:
#             del user_sessions[user_id]
#         if user_id in user_states:
#             del user_states[user_id]
#         if user_id in login_attempts:
#             del login_attempts[user_id]
#         logger.info(f"Cleaned up inactive session for user {user_id}")

# def send_email_code_outlook(email: str, code: str) -> bool:
#     """Send verification code using local Outlook application via pywin32"""
#     try:
#         # Initialize COM for this thread
#         pythoncom.CoInitialize()
        
#         # Create Outlook application object
#         outlook = win32com.client.Dispatch("Outlook.Application")
        
#         # Create mail item
#         mail = outlook.CreateItem(0)  # 0 = olMailItem
        
#         # Set email properties
#         mail.To = email
#         mail.Subject = "کد ورود به تلگرام"
#         mail.Body = f"کد ورود به تلگرام: {code}"
        
#         # Send the email
#         mail.Send()
        
#         logger.info(f"Email sent successfully to {email} via Outlook")
#         return True
        
#     except Exception as e:
#         logger.error(f"Failed to send email via Outlook to {email}: {e}")
#         return False
#     finally:
#         # Clean up COM
#         try:
#             pythoncom.CoUninitialize()
#         except:
#             pass

# async def send_email_code(email: str, code: str) -> bool:
#     """Async wrapper for sending email code"""
#     # Run the synchronous Outlook function in a thread to avoid blocking
#     loop = asyncio.get_event_loop()
#     return await loop.run_in_executor(None, send_email_code_outlook, email, code)

# async def authenticate_with_website(username: str, password: str) -> bool:
#     """Authenticate user with the company website using Playwright"""
#     try:
#         async with async_playwright() as p:
#             browser = await p.chromium.launch(headless=False)
#             context = await browser.new_context()
#             page = await context.new_page()
            
#             # Set timeout for page operations
#             page.set_default_timeout(15000)  # 15 seconds
            
#             # Navigate to login page
#             await page.goto("https://emonenco.monencogroup.com/")
            
#             # Wait for login form to be visible
#             await page.wait_for_selector("#txt_UserName", timeout=10000)
            
#             # Fill username
#             await page.fill("#txt_UserName", username)
            
#             # Fill password
#             await page.fill("#txt_PassWord", password)
            
#             # Click login button
#             await page.click("#btn_Login")
            
#             # Wait for navigation or error
#             await page.wait_for_timeout(5000)  # Wait 5 seconds
            
#             # Check if login was successful
#             current_url = page.url
#             page_content = await page.content()
            
#             await browser.close()
            
#             # Check for success indicators
#             success_indicators = [
#                 "logon.aspx" not in current_url.lower(),
#                 "خطا" not in page_content,
#                 "نادرست" not in page_content,
#                 "error" not in page_content.lower()
#             ]
            
#             is_successful = any(success_indicators)
#             logger.info(f"Website authentication for {username}: {'Success' if is_successful else 'Failed'}")
#             return is_successful
            
#     except Exception as e:
#         logger.error(f"Website authentication error for {username}: {e}")
#         return False

# async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle /start command"""
#     user_id = update.effective_user.id
#     logger.info(f"User {user_id} started the bot")
    
#     # Clean up any existing session
#     cleanup_user_session(user_id)
    
#     # Initialize new session
#     user_sessions[user_id] = TelegramBotSession(user_id)
#     user_states[user_id] = UserState.PANEL_SELECTION
#     login_attempts[user_id] = {"username_attempts": 0, "email_attempts": 0}
    
#     # Send welcome message
#     welcome_text = "من دستیار هوشمند منابع انسانی موننکو هستم. برای ارتباط با من ابتدا باید به سیستم ورود کنید:"
    
#     keyboard = [
#         [InlineKeyboardButton("پنل کارمندان", callback_data="employee_panel")],
#         [InlineKeyboardButton("پنل مشتریان", callback_data="customer_panel")]
#     ]
#     reply_markup = InlineKeyboardMarkup(keyboard)
    
#     await update.message.reply_text(welcome_text, reply_markup=reply_markup)

# def cleanup_user_session(user_id: int):
#     """Clean up all session data for a specific user"""
#     if user_id in user_sessions:
#         del user_sessions[user_id]
#     if user_id in user_states:
#         del user_states[user_id]
#     if user_id in login_attempts:
#         del login_attempts[user_id]

# async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle button callbacks"""
#     query = update.callback_query
#     user_id = query.from_user.id
#     data = query.data
    
#     await query.answer()
#     logger.info(f"User {user_id} clicked button: {data}")
    
#     if data == "employee_panel":
#         if user_id not in user_sessions:
#             await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً /start را بزنید.")
#             return
#         user_states[user_id] = UserState.USERNAME_INPUT
#         await query.edit_message_text("نام کاربری را وارد کنید:")
        
#     elif data == "customer_panel":
#         keyboard = [[InlineKeyboardButton("بازگشت", callback_data="back_to_start")]]
#         reply_markup = InlineKeyboardMarkup(keyboard)
#         await query.edit_message_text(
#             "این پنل در حال حاضر در دسترس نیست.",
#             reply_markup=reply_markup
#         )
        
#     elif data == "back_to_start":
#         await start_command_inline(query, context)
        
#     elif data == "resend_code":
#         await resend_email_code(query, context)
        
#     elif data == "new_chat":
#         await new_chat(query, context)
        
#     elif data == "logout":
#         await logout(query, context)

# async def start_command_inline(query, context):
#     """Restart the bot flow from inline button"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} restarting from inline button")
    
#     # Reset session
#     cleanup_user_session(user_id)
    
#     user_sessions[user_id] = TelegramBotSession(user_id)
#     user_states[user_id] = UserState.PANEL_SELECTION
#     login_attempts[user_id] = {"username_attempts": 0, "email_attempts": 0}
    
#     welcome_text = "من دستیار هوشمند منابع انسانی موننکو هستم. برای ارتباط با من ابتدا باید به سیستم ورود کنید:"
    
#     keyboard = [
#         [InlineKeyboardButton("پنل کارمندان", callback_data="employee_panel")],
#         [InlineKeyboardButton("پنل مشتریان", callback_data="customer_panel")]
#     ]
#     reply_markup = InlineKeyboardMarkup(keyboard)
    
#     await query.edit_message_text(welcome_text, reply_markup=reply_markup)

# async def resend_email_code(query, context):
#     """Resend email verification code"""
#     user_id = query.from_user.id
    
#     if user_id not in user_sessions:
#         await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً دوباره شروع کنید.")
#         return
    
#     session = user_sessions[user_id]
    
#     # Generate new code
#     code = ''.join([str(random.randint(1, 9)) for _ in range(5)])
#     session.email_code = code
    
#     # Reset email attempts for resend
#     login_attempts[user_id]["email_attempts"] = 0
    
#     # Send email
#     email = f"{session.username}@monencogroup.com"
#     if await send_email_code(email, code):
#         await query.edit_message_text("کد ارسالی به ایمیلتان را وارد کنید:")
#         user_states[user_id] = UserState.EMAIL_CODE_INPUT
#     else:
#         await query.edit_message_text("خطا در ارسال ایمیل. لطفاً دوباره تلاش کنید.")

# async def new_chat(query, context):
#     """Start new chat session"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} starting new chat")
    
#     if user_id in user_sessions:
#         # Generate new session ID for chat history
#         user_sessions[user_id].session_id = str(uuid.uuid4())
#         user_sessions[user_id].last_activity = datetime.now()
    
#     await query.edit_message_text("چطور میتونم کمکتون کنم؟")
#     user_states[user_id] = UserState.AUTHENTICATED

# async def logout(query, context):
#     """Logout user"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} logging out")
    
#     # Clean up session
#     cleanup_user_session(user_id)
    
#     await start_command_inline(query, context)

# async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle all text messages based on user state"""
#     user_id = update.effective_user.id
#     message_text = update.message.text
    
#     # Clean up inactive sessions
#     await cleanup_inactive_sessions()
    
#     # Check if user has active session
#     if user_id not in user_sessions or user_id not in user_states:
#         await update.message.reply_text("لطفاً ابتدا /start را بزنید.")
#         return
    
#     # Check for session timeout
#     session = user_sessions[user_id]
#     if session.authenticated_at:
#         timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
#         if (datetime.now() - session.last_activity).total_seconds() > timeout_seconds:
#             # Session expired
#             await update.message.reply_text(f"فرصت استفاده از ربات {SESSION_TIMEOUT_MINUTES} دقیقه است. در صورت استفاده مجدد باید دوباره ورود کنی.")
#             await start_command(update, context)
#             return
    
#     state = user_states[user_id]
    
#     try:
#         if state == UserState.USERNAME_INPUT:
#             await handle_username_input(update, context)
#         elif state == UserState.PASSWORD_INPUT:
#             await handle_password_input(update, context)
#         elif state == UserState.EMAIL_CODE_INPUT:
#             await handle_email_code_input(update, context)
#         elif state == UserState.AUTHENTICATED:
#             await handle_chat_message(update, context)
#     except Exception as e:
#         logger.error(f"Error handling message for user {user_id}: {e}")
#         await update.message.reply_text("خطایی رخ داد. لطفاً دوباره تلاش کنید یا /start را بزنید.")

# async def handle_username_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle username input"""
#     user_id = update.effective_user.id
#     username = update.message.text.strip()
    
#     # Validate username contains '.'
#     if '.' not in username:
#         await update.message.reply_text("نام کاربری نادرست است!\nنام کاربری را وارد کنید:")
#         return
    
#     # Store username
#     user_sessions[user_id].username = username
#     user_states[user_id] = UserState.PASSWORD_INPUT
    
#     await update.message.reply_text("رمز عبور را وارد کنید:")

# async def handle_password_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle password input"""
#     user_id = update.effective_user.id
#     password = update.message.text.strip()
    
#     session = user_sessions[user_id]
    
#     # Delete the password message for security
#     try:
#         await update.message.delete()
#     except Exception as e:
#         logger.warning(f"Could not delete password message: {e}")
    
#     # Show authentication in progress
#     auth_msg = await context.bot.send_message(
#         chat_id=user_id,
#         text="در حال اعتبارسنجی احراز هویت 🔍"
#     )
    
#     # Authenticate with website
#     is_authenticated = await authenticate_with_website(session.username, password)
    
#     if is_authenticated:
#         # Check if user exists in database, create if not
#         db = get_db()
#         try:
#             user_record = db.query(User).filter(User.username == session.username).first()
#             if not user_record:
#                 # Create new user
#                 user_record = User(
#                     username=session.username,
#                     role="user",
#                     is_active=True,
#                     last_interaction_data=datetime.utcnow()
#                 )
#                 db.add(user_record)
#                 db.commit()
#                 db.refresh(user_record)
#                 logger.info(f"Created new user: {session.username}")
            
#             session.db_user_id = user_record.id
            
#             # Generate email verification code
#             code = ''.join([str(random.randint(1, 9)) for _ in range(5)])
#             session.email_code = code
            
#             # Send verification email using local Outlook
#             email = f"{session.username}@monencogroup.com"
#             if await send_email_code(email, code):
#                 await auth_msg.edit_text("فرآیند احراز هویت با موفقیت انجام شد.\nکد ارسالی به ایمیلتان را وارد کنید:")
#                 user_states[user_id] = UserState.EMAIL_CODE_INPUT
#             else:
#                 await auth_msg.edit_text("خطا در ارسال ایمیل تایید. لطفاً دوباره تلاش کنید.")
#                 user_states[user_id] = UserState.USERNAME_INPUT
#                 await context.bot.send_message(user_id, "نام کاربری را وارد کنید:")
#         except Exception as e:
#             logger.error(f"Database error during authentication: {e}")
#             await auth_msg.edit_text("خطا در پردازش. لطفاً دوباره تلاش کنید.")
#         finally:
#             db.close()
#     else:
#         # Authentication failed
#         login_attempts[user_id]["username_attempts"] += 1
        
#         if login_attempts[user_id]["username_attempts"] >= MAX_LOGIN_ATTEMPTS:
#             await auth_msg.edit_text("حساب کاربری شما قفل شد. با کارشناس فناوری اطلاعات تماس حاصل فرمایید.")
#             cleanup_user_session(user_id)
#         else:
#             await auth_msg.edit_text("نام کاربری یا رمز عبور نادرست است.")
#             user_states[user_id] = UserState.USERNAME_INPUT
#             await context.bot.send_message(user_id, "نام کاربری را وارد کنید:")

# async def handle_email_code_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle email verification code input"""
#     user_id = update.effective_user.id
#     input_code = update.message.text.strip()
    
#     session = user_sessions[user_id]
    
#     if input_code == session.email_code:
#         # Code is correct
#         session.authenticated_at = datetime.now()
#         session.last_activity = datetime.now()
#         user_states[user_id] = UserState.AUTHENTICATED
        
#         logger.info(f"User {user_id} ({session.username}) successfully authenticated")
#         await update.message.reply_text("اعتبارسنجی با موفقیت انجام شد.\nچطور میتونم کمکتون کنم؟")
#     else:
#         # Code is incorrect
#         login_attempts[user_id]["email_attempts"] += 1
        
#         if login_attempts[user_id]["email_attempts"] >= MAX_LOGIN_ATTEMPTS:
#             await update.message.reply_text("شما بیش از 3 بار کد را اشتباه وارد کرده اید. مجدداً باید وارد سیستم شوید.")
#             await start_command(update, context)
#         else:
#             keyboard = [[InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")]]
#             reply_markup = InlineKeyboardMarkup(keyboard)
#             await update.message.reply_text(
#                 "کد وارد شده نادرست است.",
#                 reply_markup=reply_markup
#             )

# async def handle_chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle chat messages with AI after authentication"""
#     user_id = update.effective_user.id
#     message_text = update.message.text.strip()
    
#     session = user_sessions[user_id]
#     session.last_activity = datetime.now()
    
#     logger.info(f"User {user_id} sent message: {message_text[:50]}...")
    
#     try:
#         # Show typing indicator
#         await context.bot.send_chat_action(chat_id=user_id, action="typing")
        
#         # Get AI response using existing RAG system
#         response = get_answer(message_text, session.session_id, session.db_user_id)
        
#         # Create buttons for each response
#         keyboard = [
#             [InlineKeyboardButton("گفتگوی جدید", callback_data="new_chat"),
#              InlineKeyboardButton("خروج از حساب کاربری", callback_data="logout")]
#         ]
#         reply_markup = InlineKeyboardMarkup(keyboard)
        
#         await update.message.reply_text(response, reply_markup=reply_markup)
        
#     except Exception as e:
#         logger.error(f"Error getting AI response for user {user_id}: {e}")
#         await update.message.reply_text("خطایی در پردازش درخواست شما رخ داد. لطفاً دوباره تلاش کنید.")

# async def periodic_cleanup():
#     """Periodically clean up inactive sessions"""
#     while True:
#         try:
#             await cleanup_inactive_sessions()
#         except Exception as e:
#             logger.error(f"Error in periodic cleanup: {e}")
#         await asyncio.sleep(300)  # Run every 5 minutes

# async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle errors"""
#     logger.error(f"Update {update} caused error {context.error}")

# def test_outlook_connection():
#     """Test if Outlook is available and working"""
#     try:
#         # Initialize COM for this thread
#         pythoncom.CoInitialize()
        
#         outlook = win32com.client.Dispatch("Outlook.Application")
#         logger.info("✓ Outlook connection test successful")
#         return True
#     except Exception as e:
#         logger.error(f"✗ Outlook connection test failed: {e}")
#         return False
#     finally:
#         try:
#             pythoncom.CoUninitialize()
#         except:
#             pass

# def main():
#     """Start the bot"""
#     logger.info("Initializing Telegram bot...")
    
#     # Test Outlook connection first
#     if not test_outlook_connection():
#         logger.error("Outlook is not available. Please ensure Microsoft Outlook is installed and configured.")
#         return
    
#     # Validate configuration
#     if not BOT_TOKEN:
#         logger.error("Missing required configuration. Check TELEGRAM_BOT_TOKEN environment variable.")
#         return
    
#     # Create application
#     app = Application.builder().token(BOT_TOKEN).build()
    
#     # Add handlers
#     app.add_handler(CommandHandler("start", start_command))
#     app.add_handler(CallbackQueryHandler(button_callback))
#     app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
#     # Add error handler
#     app.add_error_handler(error_handler)
    
#     # Start periodic cleanup task in the background
#     loop = asyncio.get_event_loop()
#     loop.create_task(periodic_cleanup())
    
#     # Start the bot
#     logger.info("Starting Telegram bot with Outlook integration...")
#     app.run_polling()

# if __name__ == "__main__":
#     main()
# ---------------------------------------------------------------------------------------------------


# import asyncio
# import logging
# import os
# import random
# import time
# from datetime import datetime, timedelta
# from typing import Dict, Optional
# import uuid
# from dotenv import load_dotenv

# # Windows-specific imports for Outlook
# import win32com.client
# import pythoncom

# from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
# from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
# from sqlalchemy.orm import Session

# from database2 import SessionLocal, User
# from main7 import get_answer

# # Load environment variables
# load_dotenv()

# # Configure logging
# logging.basicConfig(
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#     level=logging.INFO
# )
# logger = logging.getLogger(__name__)

# # Configuration from environment variables
# BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
# SESSION_TIMEOUT_MINUTES = int(os.getenv("SESSION_TIMEOUT_MINUTES", "20"))
# MAX_LOGIN_ATTEMPTS = int(os.getenv("MAX_LOGIN_ATTEMPTS", "3"))

# # Validate required environment variables
# if not BOT_TOKEN:
#     raise ValueError("TELEGRAM_BOT_TOKEN must be set in environment variables")

# # User session states
# class UserState:
#     START = "start"
#     PANEL_SELECTION = "panel_selection"
#     USERNAME_INPUT = "username_input"
#     EMAIL_CODE_INPUT = "email_code_input"
#     AUTHENTICATED = "authenticated"

# # Global user sessions management
# user_sessions = {}  # user_id -> session_info
# user_states = {}    # user_id -> current_state
# login_attempts = {} # user_id -> {"username_attempts": int, "email_attempts": int}

# class TelegramBotSession:
#     def __init__(self, user_id: int):
#         self.user_id = user_id
#         self.username = None
#         self.user_name = None  # Name extracted from username (part after dot)
#         self.email_code = None
#         self.code_sent_time = None  # Time when code was sent
#         self.session_id = str(uuid.uuid4())
#         self.db_user_id = None
#         self.last_activity = datetime.now()
#         self.authenticated_at = None

# def get_db():
#     return SessionLocal()

# async def cleanup_inactive_sessions():
#     """Clean up sessions that have been inactive for more than configured timeout"""
#     current_time = datetime.now()
#     timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
#     inactive_users = []
    
#     for user_id, session in user_sessions.items():
#         if session.authenticated_at and (current_time - session.last_activity).total_seconds() > timeout_seconds:
#             inactive_users.append(user_id)
    
#     for user_id in inactive_users:
#         if user_id in user_sessions:
#             del user_sessions[user_id]
#         if user_id in user_states:
#             del user_states[user_id]
#         if user_id in login_attempts:
#             del login_attempts[user_id]
#         logger.info(f"Cleaned up inactive session for user {user_id}")

# def send_email_code_outlook(email: str, code: str) -> bool:
#     """Send verification code using local Outlook application via pywin32"""
#     try:
#         # Initialize COM for this thread
#         pythoncom.CoInitialize()
        
#         # Create Outlook application object
#         outlook = win32com.client.Dispatch("Outlook.Application")
        
#         # Create mail item
#         mail = outlook.CreateItem(0)  # 0 = olMailItem
        
#         # Set email properties
#         mail.To = email
#         mail.Subject = "کد ورود به تلگرام"
#         mail.Body = f"کد ورود به تلگرام: {code}"
        
#         # Send the email
#         mail.Send()
        
#         logger.info(f"Email sent successfully to {email} via Outlook")
#         return True
        
#     except Exception as e:
#         logger.error(f"Failed to send email via Outlook to {email}: {e}")
#         return False
#     finally:
#         # Clean up COM
#         try:
#             pythoncom.CoUninitialize()
#         except:
#             pass

# async def send_email_code(email: str, code: str) -> bool:
#     """Async wrapper for sending email code"""
#     # Run the synchronous Outlook function in a thread to avoid blocking
#     loop = asyncio.get_event_loop()
#     return await loop.run_in_executor(None, send_email_code_outlook, email, code)

# async def send_verification_code(user_id: int, session: TelegramBotSession) -> bool:
#     """Send verification code and start timer"""
#     # Generate email verification code
#     code = ''.join([str(random.randint(1, 9)) for _ in range(5)])
#     session.email_code = code
#     session.code_sent_time = datetime.now()
    
#     # Send verification email using local Outlook
#     email = f"{session.username}@monencogroup.com"
#     return await send_email_code(email, code)

# def is_code_expired(session: TelegramBotSession) -> bool:
#     """Check if verification code has expired (30 seconds)"""
#     if not session.code_sent_time:
#         return True
#     return (datetime.now() - session.code_sent_time).total_seconds() > 30

# def get_remaining_time(session: TelegramBotSession) -> int:
#     """Get remaining time in seconds for code validity"""
#     if not session.code_sent_time:
#         return 0
#     elapsed = (datetime.now() - session.code_sent_time).total_seconds()
#     remaining = max(0, 30 - int(elapsed))
#     return remaining

# async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle /start command"""
#     user_id = update.effective_user.id
#     logger.info(f"User {user_id} started the bot")
    
#     # Clean up any existing session
#     cleanup_user_session(user_id)
    
#     # Initialize new session
#     user_sessions[user_id] = TelegramBotSession(user_id)
#     user_states[user_id] = UserState.PANEL_SELECTION
#     login_attempts[user_id] = {"email_attempts": 0}  # Only email attempts now
    
#     # Send welcome message
#     welcome_text = "من دستیار هوشمند منابع انسانی موننکو هستم. برای ارتباط با من ابتدا باید به سیستم ورود کنید:"
    
#     keyboard = [
#         [InlineKeyboardButton("پنل کارمندان", callback_data="employee_panel")],
#         [InlineKeyboardButton("پنل مشتریان", callback_data="customer_panel")]
#     ]
#     reply_markup = InlineKeyboardMarkup(keyboard)
    
#     await update.message.reply_text(welcome_text, reply_markup=reply_markup)

# def cleanup_user_session(user_id: int):
#     """Clean up all session data for a specific user"""
#     if user_id in user_sessions:
#         del user_sessions[user_id]
#     if user_id in user_states:
#         del user_states[user_id]
#     if user_id in login_attempts:
#         del login_attempts[user_id]

# async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle button callbacks"""
#     query = update.callback_query
#     user_id = query.from_user.id
#     data = query.data
    
#     await query.answer()
#     logger.info(f"User {user_id} clicked button: {data}")
    
#     if data == "employee_panel":
#         if user_id not in user_sessions:
#             await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً /start را بزنید.")
#             return
#         user_states[user_id] = UserState.USERNAME_INPUT
#         await query.edit_message_text("نام کاربری را وارد کنید:")
        
#     elif data == "customer_panel":
#         keyboard = [[InlineKeyboardButton("بازگشت", callback_data="back_to_start")]]
#         reply_markup = InlineKeyboardMarkup(keyboard)
#         await query.edit_message_text(
#             "این پنل در حال حاضر در دسترس نیست.",
#             reply_markup=reply_markup
#         )
        
#     elif data == "back_to_start":
#         await start_command_inline(query, context)
        
#     elif data == "resend_code":
#         await resend_email_code(query, context)
        
#     elif data == "new_chat":
#         await new_chat(query, context)
        
#     elif data == "logout":
#         await logout(query, context)

# async def start_command_inline(query, context):
#     """Restart the bot flow from inline button"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} restarting from inline button")
    
#     # Reset session
#     cleanup_user_session(user_id)
    
#     user_sessions[user_id] = TelegramBotSession(user_id)
#     user_states[user_id] = UserState.PANEL_SELECTION
#     login_attempts[user_id] = {"email_attempts": 0}  # Only email attempts now
    
#     welcome_text = "من دستیار هوشمند منابع انسانی موننکو هستم. برای ارتباط با من ابتدا باید به سیستم ورود کنید:"
    
#     keyboard = [
#         [InlineKeyboardButton("پنل کارمندان", callback_data="employee_panel")],
#         [InlineKeyboardButton("پنل مشتریان", callback_data="customer_panel")]
#     ]
#     reply_markup = InlineKeyboardMarkup(keyboard)
    
#     await query.edit_message_text(welcome_text, reply_markup=reply_markup)

# async def resend_email_code(query, context):
#     """Resend email verification code"""
#     user_id = query.from_user.id
    
#     if user_id not in user_sessions:
#         await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً دوباره شروع کنید.")
#         return
    
#     session = user_sessions[user_id]
    
#     # Reset email attempts for resend
#     login_attempts[user_id]["email_attempts"] = 0
    
#     # Send new verification code
#     if await send_verification_code(user_id, session):
#         await query.edit_message_text("کد ارسالی به ایمیل سازمانی را وارد کنید:\n\n⏰ کد تا 30 ثانیه معتبر است")
#         user_states[user_id] = UserState.EMAIL_CODE_INPUT
#     else:
#         await query.edit_message_text("خطا در ارسال ایمیل. لطفاً دوباره تلاش کنید.")

# async def new_chat(query, context):
#     """Start new chat session"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} starting new chat")
    
#     if user_id in user_sessions:
#         # Generate new session ID for chat history
#         user_sessions[user_id].session_id = str(uuid.uuid4())
#         user_sessions[user_id].last_activity = datetime.now()
    
#     await query.edit_message_text("چطور میتونم کمکتون کنم؟")
#     user_states[user_id] = UserState.AUTHENTICATED

# async def logout(query, context):
#     """Logout user"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} logging out")
    
#     # Clean up session
#     cleanup_user_session(user_id)
    
#     await start_command_inline(query, context)

# async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle all text messages based on user state"""
#     user_id = update.effective_user.id
#     message_text = update.message.text
    
#     # Check if user has active session
#     if user_id not in user_sessions or user_id not in user_states:
#         await update.message.reply_text("لطفاً ابتدا /start را بزنید.")
#         return
    
#     # Check for session timeout
#     session = user_sessions[user_id]
#     if session.authenticated_at:
#         timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
#         if (datetime.now() - session.last_activity).total_seconds() > timeout_seconds:
#             # Session expired
#             await update.message.reply_text(f"فرصت استفاده از ربات {SESSION_TIMEOUT_MINUTES} دقیقه است. در صورت استفاده مجدد باید دوباره ورود کنی.")
#             await start_command(update, context)
#             return
    
#     state = user_states[user_id]
    
#     try:
#         if state == UserState.USERNAME_INPUT:
#             await handle_username_input(update, context)
#         elif state == UserState.EMAIL_CODE_INPUT:
#             await handle_email_code_input(update, context)
#         elif state == UserState.AUTHENTICATED:
#             await handle_chat_message(update, context)
#     except Exception as e:
#         logger.error(f"Error handling message for user {user_id}: {e}")
#         await update.message.reply_text("خطایی رخ داد. لطفاً دوباره تلاش کنید یا /start را بزنید.")

# async def handle_username_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle username input and send verification code"""
#     user_id = update.effective_user.id
#     username = update.message.text.strip()
    
#     # Validate username contains '.'
#     if '.' not in username:
#         await update.message.reply_text("نام کاربری نادرست است!\nنام کاربری را وارد کنید:")
#         return
    
#     # Extract name from username (part after the dot)
#     try:
#         name_part = username.split('.')[1]
#         if not name_part:  # Check if there's actually text after the dot
#             await update.message.reply_text("نام کاربری نادرست است!\nنام کاربری را وارد کنید:")
#             return
#         user_sessions[user_id].user_name = name_part
#     except (IndexError, AttributeError):
#         await update.message.reply_text("نام کاربری نادرست است!\nنام کاربری را وارد کنید:")
#         return
    
#     # Store username
#     user_sessions[user_id].username = username
    
#     # Check if user exists in database, create if not
#     db = get_db()
#     try:
#         user_record = db.query(User).filter(User.username == username).first()
#         if not user_record:
#             # Create new user
#             user_record = User(
#                 username=username,
#                 role="user",
#                 is_active=True,
#                 last_interaction_data=datetime.utcnow()
#             )
#             db.add(user_record)
#             db.commit()
#             db.refresh(user_record)
#             logger.info(f"Created new user: {username}")
        
#         user_sessions[user_id].db_user_id = user_record.id
        
#         # Send verification code
#         if await send_verification_code(user_id, user_sessions[user_id]):
#             # Send message with simple timer notice
#             await update.message.reply_text("کد ارسالی به ایمیل سازمانی را وارد کنید:\n\n⏰ کد تا 30 ثانیه معتبر است")
#             user_states[user_id] = UserState.EMAIL_CODE_INPUT
#         else:
#             await update.message.reply_text("خطا در ارسال ایمیل تایید. لطفاً دوباره تلاش کنید.")
#             # Don't change state, let user try again with same username
            
#     except Exception as e:
#         logger.error(f"Database error during username validation: {e}")
#         await update.message.reply_text("خطا در ارسال ایمیل. لطفاً دوباره تلاش کنید.")
#         # Don't change state, let user try again
#     finally:
#         db.close()

# async def start_countdown_timer(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int):
#     """Start countdown timer for verification code"""
#     # Send initial message
#     message = await update.message.reply_text("کد ارسالی به ایمیل سازمانی را وارد کنید:\n\n⏰ باقی مانده: 30 ثانیه")
    
#     # Store message ID for updating
#     context.user_data[f'timer_message_{user_id}'] = message.message_id
    
#     # Schedule timer updates
#     for i in range(29, -1, -1):
#         context.job_queue.run_once(
#             update_timer_callback,
#             when=30-i,
#             data={'user_id': user_id, 'chat_id': update.effective_chat.id, 'remaining': i},
#             name=f'timer_{user_id}_{30-i}'
#         )

# async def update_timer_callback(context: ContextTypes.DEFAULT_TYPE):
#     """Update countdown timer"""
#     job_data = context.job.data
#     user_id = job_data['user_id']
#     chat_id = job_data['chat_id']
#     remaining = job_data['remaining']
    
#     # Check if user session still exists
#     if user_id not in user_sessions:
#         return
    
#     message_id = context.user_data.get(f'timer_message_{user_id}')
#     if not message_id:
#         return
    
#     try:
#         if remaining > 0:
#             # Update timer
#             new_text = f"کد ارسالی به ایمیل سازمانی را وارد کنید:\n\n⏰ باقی مانده: {remaining} ثانیه"
#             await context.bot.edit_message_text(
#                 chat_id=chat_id,
#                 message_id=message_id,
#                 text=new_text
#             )
#         else:
#             # Timer expired, show resend button
#             keyboard = [[InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")]]
#             reply_markup = InlineKeyboardMarkup(keyboard)
#             await context.bot.edit_message_text(
#                 chat_id=chat_id,
#                 message_id=message_id,
#                 text="اعتبار کد اعتبارسنجی به پایان رسید. لطفا دوباره تلاش کنید",
#                 reply_markup=reply_markup
#             )
#     except Exception as e:
#         logger.error(f"Error updating timer: {e}")

# async def handle_password_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle password input"""
#     user_id = update.effective_user.id
#     password = update.message.text.strip()
    
#     session = user_sessions[user_id]
    
#     # Delete the password message for security
#     try:
#         await update.message.delete()
#     except Exception as e:
#         logger.warning(f"Could not delete password message: {e}")
    
#     # Show authentication in progress
#     auth_msg = await context.bot.send_message(
#         chat_id=user_id,
#         text="در حال اعتبارسنجی احراز هویت 🔍"
#     )
    
#     # Authenticate with website
#     is_authenticated = await authenticate_with_website(session.username, password)
    
#     if is_authenticated:
#         # Check if user exists in database, create if not
#         db = get_db()
#         try:
#             user_record = db.query(User).filter(User.username == session.username).first()
#             if not user_record:
#                 # Create new user
#                 user_record = User(
#                     username=session.username,
#                     role="user",
#                     is_active=True,
#                     last_interaction_data=datetime.utcnow()
#                 )
#                 db.add(user_record)
#                 db.commit()
#                 db.refresh(user_record)
#                 logger.info(f"Created new user: {session.username}")
            
#             session.db_user_id = user_record.id
            
#             # Generate email verification code
#             code = ''.join([str(random.randint(1, 9)) for _ in range(5)])
#             session.email_code = code
            
#             # Send verification email using local Outlook
#             email = f"{session.username}@monencogroup.com"
#             if await send_email_code(email, code):
#                 await auth_msg.edit_text("فرآیند احراز هویت با موفقیت انجام شد.\nکد ارسالی به ایمیلتان را وارد کنید:")
#                 user_states[user_id] = UserState.EMAIL_CODE_INPUT
#             else:
#                 await auth_msg.edit_text("خطا در ارسال ایمیل تایید. لطفاً دوباره تلاش کنید.")
#                 user_states[user_id] = UserState.USERNAME_INPUT
#                 await context.bot.send_message(user_id, "نام کاربری را وارد کنید:")
#         except Exception as e:
#             logger.error(f"Database error during authentication: {e}")
#             await auth_msg.edit_text("خطا در پردازش. لطفاً دوباره تلاش کنید.")
#         finally:
#             db.close()
#     else:
#         # Authentication failed
#         login_attempts[user_id]["username_attempts"] += 1
        
#         if login_attempts[user_id]["username_attempts"] >= MAX_LOGIN_ATTEMPTS:
#             await auth_msg.edit_text("حساب کاربری شما قفل شد. با کارشناس فناوری اطلاعات تماس حاصل فرمایید.")
#             cleanup_user_session(user_id)
#         else:
#             await auth_msg.edit_text("نام کاربری یا رمز عبور نادرست است.")
#             user_states[user_id] = UserState.USERNAME_INPUT
#             await context.bot.send_message(user_id, "نام کاربری را وارد کنید:")

# async def handle_email_code_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle email verification code input"""
#     user_id = update.effective_user.id
#     input_code = update.message.text.strip()
    
#     if user_id not in user_sessions:
#         await update.message.reply_text("خطا: جلسه یافت نشد. لطفاً /start را بزنید.")
#         return
    
#     session = user_sessions[user_id]
    
#     # Check if code has expired
#     if is_code_expired(session):
#         keyboard = [[InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")]]
#         reply_markup = InlineKeyboardMarkup(keyboard)
#         await update.message.reply_text(
#             "اعتبار کد اعتبارسنجی به پایان رسید. لطفا دوباره تلاش کنید",
#             reply_markup=reply_markup
#         )
#         return
    
#     if input_code == session.email_code:
#         # Code is correct
#         session.authenticated_at = datetime.now()
#         session.last_activity = datetime.now()
#         user_states[user_id] = UserState.AUTHENTICATED
        
#         # Reset email attempts
#         login_attempts[user_id]["email_attempts"] = 0
        
#         logger.info(f"User {user_id} ({session.username}) successfully authenticated")
        
#         # Send success message
#         await update.message.reply_text("فرآیند احراز هویت با موفقیت انجام شد")
        
#         # Send personalized welcome message
#         user_name = session.user_name or "کاربر"
#         await update.message.reply_text(f"سلام {user_name} عزیز\n من دستیار هوش مصنوعی منابع انسانی در شرکت مهندسین مشاور موننکو ایران هستم. ماموریت من ارائه پاسخ‌های دقیق و جامع به پرسش‌های مرتبط با امور منابع انسانی شماست.\n چطور میتونم بهتون کمک کنم؟")
        
#     else:
#         # Code is incorrect
#         login_attempts[user_id]["email_attempts"] += 1
        
#         if login_attempts[user_id]["email_attempts"] >= MAX_LOGIN_ATTEMPTS:
#             await update.message.reply_text("شما بیش از 3 بار کد را اشتباه وارد کرده اید. مجدداً باید وارد سیستم شوید.")
#             await start_command(update, context)
#         else:
#             keyboard = [[InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")]]
#             reply_markup = InlineKeyboardMarkup(keyboard)
#             await update.message.reply_text(
#                 "کد وارد شده نادرست است!",
#                 reply_markup=reply_markup
#             )

# async def handle_chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle chat messages with AI after authentication"""
#     user_id = update.effective_user.id
#     message_text = update.message.text.strip()
    
#     session = user_sessions[user_id]
#     session.last_activity = datetime.now()
    
#     logger.info(f"User {user_id} sent message: {message_text[:50]}...")
    
#     try:
#         # Show typing indicator
#         await context.bot.send_chat_action(chat_id=user_id, action="typing")
        
#         # Get AI response using existing RAG system
#         response = get_answer(message_text, session.session_id, session.db_user_id)
        
#         # Create buttons for each response
#         keyboard = [
#             [InlineKeyboardButton("گفتگوی جدید", callback_data="new_chat"),
#              InlineKeyboardButton("خروج از حساب کاربری", callback_data="logout")]
#         ]
#         reply_markup = InlineKeyboardMarkup(keyboard)
        
#         await update.message.reply_text(response, reply_markup=reply_markup)
        
#     except Exception as e:
#         logger.error(f"Error getting AI response for user {user_id}: {e}")
#         await update.message.reply_text("خطایی در پردازش درخواست شما رخ داد. لطفاً دوباره تلاش کنید.")

# async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle errors"""
#     logger.error(f"Update {update} caused error {context.error}")

# def test_outlook_connection():
#     """Test if Outlook is available and working"""
#     try:
#         # Initialize COM for this thread
#         pythoncom.CoInitialize()
        
#         outlook = win32com.client.Dispatch("Outlook.Application")
#         logger.info("✓ Outlook connection test successful")
#         return True
#     except Exception as e:
#         logger.error(f"✗ Outlook connection test failed: {e}")
#         return False
#     finally:
#         try:
#             pythoncom.CoUninitialize()
#         except:
#             pass
# def main():
#     """Start the bot"""
#     logger.info("Initializing Telegram bot...")
    
#     # Test Outlook connection first
#     if not test_outlook_connection():
#         logger.error("Outlook is not available. Please ensure Microsoft Outlook is installed and configured.")
#         return
    
#     # Validate configuration
#     if not BOT_TOKEN:
#         logger.error("Missing required configuration. Check TELEGRAM_BOT_TOKEN environment variable.")
#         return
    
#     # Create application
#     app = Application.builder().token(BOT_TOKEN).build()
    
#     # Add handlers
#     app.add_handler(CommandHandler("start", start_command))
#     app.add_handler(CallbackQueryHandler(button_callback))
#     app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
#     # Add error handler
#     app.add_error_handler(error_handler)
    
#     # Start the bot
#     logger.info("Starting Telegram bot with Outlook integration...")
#     app.run_polling()

# if __name__ == "__main__":
#     main()


# -------------------------------------------------------------------------



# import asyncio
# import logging
# import os
# import random
# import time
# import re
# from datetime import datetime, timedelta
# from typing import Dict, Optional
# import uuid
# from dotenv import load_dotenv

# # Windows-specific imports for Outlook
# import win32com.client
# import pythoncom

# from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
# from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
# from sqlalchemy.orm import Session

# from database2 import SessionLocal, User
# from main7 import get_answer

# # Load environment variables
# load_dotenv()

# # Configure logging
# logging.basicConfig(
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#     level=logging.INFO
# )
# logger = logging.getLogger(__name__)

# # Configuration from environment variables
# BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
# SESSION_TIMEOUT_MINUTES = int(os.getenv("SESSION_TIMEOUT_MINUTES", "20"))
# MAX_LOGIN_ATTEMPTS = int(os.getenv("MAX_LOGIN_ATTEMPTS", "3"))

# # Validate required environment variables
# if not BOT_TOKEN:
#     raise ValueError("TELEGRAM_BOT_TOKEN must be set in environment variables")

# # User session states
# class UserState:
#     START = "start"
#     PANEL_SELECTION = "panel_selection"
#     USERNAME_INPUT = "username_input"
#     EMAIL_CODE_INPUT = "email_code_input"
#     AUTHENTICATED = "authenticated"

# # Global user sessions management
# user_sessions = {}  # user_id -> session_info
# user_states = {}    # user_id -> current_state
# login_attempts = {} # user_id -> {"email_attempts": int}

# class TelegramBotSession:
#     def __init__(self, user_id: int):
#         self.user_id = user_id
#         self.username = None
#         self.user_name = None  # Name extracted from username (part after dot)
#         self.email_code = None
#         self.code_sent_time = None  # Time when code was sent
#         self.code_timer_job = None  # Job for auto-expiring code
#         self.session_id = str(uuid.uuid4())
#         self.db_user_id = None
#         self.last_activity = datetime.now()
#         self.authenticated_at = None  # Time when user completed authentication

# def get_db():
#     return SessionLocal()

# def validate_and_format_username(username: str) -> tuple[bool, str, str]:
#     """
#     Validate username format and return formatted version
#     Returns: (is_valid, formatted_username, error_message)
#     """
#     # Remove any spaces
#     username = username.strip()
    
#     # Check if username contains exactly one dot
#     if username.count('.') != 1:
#         return False, "", "نام کاربری نادرست است!"
    
#     # Check if username contains only English letters and one dot
#     if not re.match(r'^[a-zA-Z]+\.[a-zA-Z]+$', username):
#         return False, "", "نام کاربری نادرست است!"
    
#     # Split username by dot
#     parts = username.split('.')
#     if len(parts) != 2 or not parts[0] or not parts[1]:
#         return False, "", "نام کاربری نادرست است!"
    
#     # Format: first part first letter uppercase, second part first letter lowercase
#     lastname = parts[0].lower().capitalize()  # First letter uppercase, rest lowercase
#     firstname = parts[1].lower()  # All lowercase
    
#     formatted_username = f"{lastname}.{firstname}"
    
#     return True, formatted_username, ""

# def set_user_active_status(db: Session, username: str, is_active: bool) -> bool:
#     """Set user active status in database"""
#     try:
#         user = db.query(User).filter(User.username == username).first()
#         if user:
#             user.is_active = is_active
#             db.commit()
#             return True
#         return False
#     except Exception as e:
#         logger.error(f"Error setting user active status: {e}")
#         return False

# def check_user_active_elsewhere(db: Session, username: str) -> bool:
#     """Check if user is already active on another device"""
#     try:
#         user = db.query(User).filter(User.username == username).first()
#         return user and user.is_active
#     except Exception as e:
#         logger.error(f"Error checking user active status: {e}")
#         return False

# def send_email_code_outlook(email: str, code: str) -> bool:
#     """Send verification code using local Outlook application via pywin32"""
#     try:
#         logger.info(f"Initializing COM for email to {email}")
#         # Initialize COM for this thread
#         pythoncom.CoInitialize()
        
#         logger.info("Creating Outlook application object")
#         # Create Outlook application object
#         outlook = win32com.client.Dispatch("Outlook.Application")
        
#         logger.info("Creating mail item")
#         # Create mail item
#         mail = outlook.CreateItem(0)  # 0 = olMailItem
        
#         # Set email properties
#         mail.To = email
#         mail.Subject = "کد ورود به تلگرام"
#         mail.Body = f"کد ورود به تلگرام: {code}"
        
#         logger.info(f"Sending email to {email}")
#         # Send the email
#         mail.Send()
        
#         logger.info(f"Email sent successfully to {email} via Outlook")
#         return True
        
#     except Exception as e:
#         logger.error(f"Failed to send email via Outlook to {email}: {e}")
#         logger.error(f"Error type: {type(e).__name__}")
#         logger.error(f"Error details: {str(e)}")
#         return False
#     finally:
#         # Clean up COM
#         try:
#             logger.info("Cleaning up COM")
#             pythoncom.CoUninitialize()
#         except Exception as cleanup_error:
#             logger.error(f"Error during COM cleanup: {cleanup_error}")

# async def send_email_code(email: str, code: str) -> bool:
#     """Async wrapper for sending email code"""
#     try:
#         logger.info(f"Starting async email send to {email}")
#         # Run the synchronous Outlook function in a thread to avoid blocking
#         loop = asyncio.get_event_loop()
#         result = await loop.run_in_executor(None, send_email_code_outlook, email, code)
#         logger.info(f"Async email send result: {result}")
#         return result
#     except Exception as e:
#         logger.error(f"Error in async email wrapper: {e}")
#         return False

# async def auto_expire_code_callback(context: ContextTypes.DEFAULT_TYPE):
#     """Automatically expire verification code after 30 seconds"""
#     job_data = context.job.data
#     user_id = job_data['user_id']
#     chat_id = job_data['chat_id']
    
#     # Check if user session still exists and code hasn't been used
#     if user_id in user_sessions and user_id in user_states:
#         if user_states[user_id] == UserState.EMAIL_CODE_INPUT:
#             session = user_sessions[user_id]
#             if is_code_expired(session):
#                 # Send expiry message with resend button
#                 keyboard = [[InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")]]
#                 reply_markup = InlineKeyboardMarkup(keyboard)
#                 try:
#                     await context.bot.send_message(
#                         chat_id=chat_id,
#                         text="اعتبار کد اعتبارسنجی به پایان رسید. لطفا دوباره تلاش کنید",
#                         reply_markup=reply_markup
#                     )
#                     logger.info(f"Auto-expired code for user {user_id}")
#                 except Exception as e:
#                     logger.error(f"Error sending auto-expire message: {e}")

# async def send_verification_code(user_id: int, session: TelegramBotSession, context: ContextTypes.DEFAULT_TYPE) -> bool:
#     """Send verification code and start auto-expiry timer"""
#     try:
#         # Generate email verification code
#         code = ''.join([str(random.randint(1, 9)) for _ in range(5)])
#         session.email_code = code
#         session.code_sent_time = datetime.now()
        
#         logger.info(f"Generated code {code} for user {user_id}")
        
#         # Cancel any existing timer
#         if session.code_timer_job:
#             session.code_timer_job.schedule_removal()
        
#         # Send verification email using local Outlook
#         email = f"{session.username}@monencogroup.com"
#         logger.info(f"Attempting to send email to {email}")
        
#         email_sent = await send_email_code(email, code)
        
#         if email_sent:
#             logger.info(f"Email sent successfully to {email}")
            
#             # Only schedule timer if email was sent successfully
#             try:
#                 session.code_timer_job = context.job_queue.run_once(
#                     auto_expire_code_callback,
#                     when=30,
#                     data={'user_id': user_id, 'chat_id': user_id}
#                 )
#                 logger.info(f"Timer scheduled for user {user_id}")
#             except Exception as timer_error:
#                 logger.error(f"Failed to schedule timer: {timer_error}")
#                 # Continue without timer - not critical
            
#             return True
#         else:
#             logger.error(f"Failed to send email to {email}")
#             return False
            
#     except Exception as e:
#         logger.error(f"Error in send_verification_code: {e}")
#         return False

# def is_code_expired(session: TelegramBotSession) -> bool:
#     """Check if verification code has expired (30 seconds)"""
#     if not session.code_sent_time:
#         return True
#     return (datetime.now() - session.code_sent_time).total_seconds() > 30

# async def cleanup_inactive_sessions():
#     """Clean up sessions that have been inactive for more than configured timeout"""
#     current_time = datetime.now()
#     timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
#     inactive_users = []
    
#     for user_id, session in user_sessions.items():
#         if session.authenticated_at and (current_time - session.last_activity).total_seconds() > timeout_seconds:
#             inactive_users.append(user_id)
    
#     for user_id in inactive_users:
#         if user_id in user_sessions:
#             del user_sessions[user_id]
#         if user_id in user_states:
#             del user_states[user_id]
#         if user_id in login_attempts:
#             del login_attempts[user_id]
#         logger.info(f"Cleaned up inactive session for user {user_id}")

# async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle /start command"""
#     user_id = update.effective_user.id
#     logger.info(f"User {user_id} started the bot")
    
#     # If user has existing session, logout from database
#     if user_id in user_sessions:
#         old_session = user_sessions[user_id]
#         if old_session.username:
#             db = get_db()
#             try:
#                 set_user_active_status(db, old_session.username, False)
#                 logger.info(f"Logged out user {old_session.username} due to /start command")
#             except:
#                 pass
#             finally:
#                 db.close()
    
#     # Clean up any existing session
#     cleanup_user_session(user_id)
    
#     # Initialize new session
#     user_sessions[user_id] = TelegramBotSession(user_id)
#     user_states[user_id] = UserState.PANEL_SELECTION
#     login_attempts[user_id] = {"email_attempts": 0}  # Only email attempts now
    
#     # Send welcome message
#     welcome_text = "من دستیار هوشمند منابع انسانی موننکو هستم. برای ارتباط با من ابتدا باید به سیستم ورود کنید:"
    
#     keyboard = [
#         [InlineKeyboardButton("پنل کارمندان", callback_data="employee_panel")],
#         [InlineKeyboardButton("پنل مشتریان", callback_data="customer_panel")]
#     ]
#     reply_markup = InlineKeyboardMarkup(keyboard)
    
#     await update.message.reply_text(welcome_text, reply_markup=reply_markup)

# def cleanup_user_session(user_id: int):
#     """Clean up all session data for a specific user"""
#     if user_id in user_sessions:
#         session = user_sessions[user_id]
#         # Cancel any active timer jobs
#         if session.code_timer_job:
#             session.code_timer_job.schedule_removal()
#         del user_sessions[user_id]
#     if user_id in user_states:
#         del user_states[user_id]
#     if user_id in login_attempts:
#         del login_attempts[user_id]

# async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle button callbacks"""
#     query = update.callback_query
#     user_id = query.from_user.id
#     data = query.data
    
#     try:
#         await query.answer()
#         logger.info(f"User {user_id} clicked button: {data}")
        
#         if data == "employee_panel":
#             if user_id not in user_sessions:
#                 await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً /start را بزنید.")
#                 return
#             user_states[user_id] = UserState.USERNAME_INPUT
#             await query.edit_message_text("نام کاربری را وارد کنید:")
            
#         elif data == "customer_panel":
#             keyboard = [[InlineKeyboardButton("بازگشت", callback_data="back_to_start")]]
#             reply_markup = InlineKeyboardMarkup(keyboard)
#             await query.edit_message_text(
#                 "این پنل در حال حاضر در دسترس نیست.",
#                 reply_markup=reply_markup
#             )
            
#         elif data == "back_to_start":
#             await start_command_inline(query, context)
            
#         elif data == "resend_code":
#             await resend_email_code(query, context)
            
#         elif data == "new_chat":
#             await new_chat(query, context)
            
#         elif data == "logout":
#             await logout(query, context)
            
#     except Exception as e:
#         logger.error(f"Error in button callback: {e}")
#         try:
#             await query.message.reply_text("خطا در پردازش درخواست. لطفاً دوباره تلاش کنید.")
#         except:
#             pass

# async def start_command_inline(query, context):
#     """Restart the bot flow from inline button"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} restarting from inline button")
    
#     # Reset session
#     cleanup_user_session(user_id)
    
#     user_sessions[user_id] = TelegramBotSession(user_id)
#     user_states[user_id] = UserState.PANEL_SELECTION
#     login_attempts[user_id] = {"email_attempts": 0}  # Only email attempts now
    
#     welcome_text = "من دستیار هوشمند منابع انسانی موننکو هستم. برای ارتباط با من ابتدا باید به سیستم ورود کنید:"
    
#     keyboard = [
#         [InlineKeyboardButton("پنل کارمندان", callback_data="employee_panel")],
#         [InlineKeyboardButton("پنل مشتریان", callback_data="customer_panel")]
#     ]
#     reply_markup = InlineKeyboardMarkup(keyboard)
    
#     await query.edit_message_text(welcome_text, reply_markup=reply_markup)

# async def handle_username_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle username input with validation and single-device check"""
#     user_id = update.effective_user.id
#     username = update.message.text.strip()
    
#     logger.info(f"User {user_id} entered username: {username}")
    
#     # Validate and format username
#     is_valid, formatted_username, error_message = validate_and_format_username(username)
    
#     if not is_valid:
#         logger.info(f"Invalid username format for user {user_id}: {username}")
#         await update.message.reply_text(f"{error_message}\nنام کاربری را وارد کنید:")
#         return
    
#     logger.info(f"Username formatted from '{username}' to '{formatted_username}'")
    
#     # Extract name from formatted username (part after the dot)
#     name_part = formatted_username.split('.')[1]
#     user_sessions[user_id].user_name = name_part
#     user_sessions[user_id].username = formatted_username
    
#     # Check if user is already active on another device
#     db = get_db()
#     try:
#         logger.info(f"Checking if user {formatted_username} is active elsewhere")
#         if check_user_active_elsewhere(db, formatted_username):
#             logger.info(f"User {formatted_username} is already active on another device")
#             await update.message.reply_text("شما با دستگاه دیگری در ربات فعال هستید.\nنام کاربری را وارد کنید:")
#             return
        
#         logger.info(f"User {formatted_username} is not active elsewhere")
        
#         # Check if user exists in database, create if not
#         user_record = db.query(User).filter(User.username == formatted_username).first()
#         if not user_record:
#             logger.info(f"Creating new user: {formatted_username}")
#             # Create new user with is_active=False by default
#             user_record = User(
#                 username=formatted_username,
#                 role="user",
#                 is_active=False,
#                 last_interaction_data=datetime.utcnow()
#             )
#             db.add(user_record)
#             db.commit()
#             db.refresh(user_record)
#             logger.info(f"Created new user: {formatted_username} with ID: {user_record.id}")
#         else:
#             logger.info(f"Found existing user: {formatted_username} with ID: {user_record.id}")
        
#         user_sessions[user_id].db_user_id = user_record.id
        
#         # Send verification code
#         logger.info(f"Attempting to send verification code for user {formatted_username}")
        
#         if await send_verification_code(user_id, user_sessions[user_id], context):
#             logger.info(f"Verification code sent successfully for user {formatted_username}")
#             # Send message with simple timer notice
#             await update.message.reply_text("کد ارسالی به ایمیل سازمانی را وارد کنید:\n\n⏰ کد تا 30 ثانیه معتبر است")
#             user_states[user_id] = UserState.EMAIL_CODE_INPUT
#         else:
#             logger.error(f"Failed to send verification code for user {formatted_username}")
#             await update.message.reply_text("خطا در ارسال ایمیل تایید. لطفاً دوباره تلاش کنید.\nنام کاربری را وارد کنید:")
#             # Don't change state, let user try again with same username
            
#     except Exception as e:
#         logger.error(f"Database error during username validation for {formatted_username}: {e}")
#         await update.message.reply_text("خطا در ارسال ایمیل. لطفاً دوباره تلاش کنید.\nنام کاربری را وارد کنید:")
#         # Don't change state, let user try again
#     finally:
#         db.close()

# async def handle_email_code_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle email verification code input"""
#     user_id = update.effective_user.id
#     input_code = update.message.text.strip()
    
#     if user_id not in user_sessions:
#         await update.message.reply_text("خطا: جلسه یافت نشد. لطفاً /start را بزنید.")
#         return
    
#     session = user_sessions[user_id]
    
#     # Cancel the auto-expiry timer since user is interacting
#     if session.code_timer_job:
#         session.code_timer_job.schedule_removal()
#         session.code_timer_job = None
    
#     # Check if code has expired
#     if is_code_expired(session):
#         keyboard = [[InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")]]
#         reply_markup = InlineKeyboardMarkup(keyboard)
#         await update.message.reply_text(
#             "اعتبار کد اعتبارسنجی به پایان رسید. لطفا دوباره تلاش کنید",
#             reply_markup=reply_markup
#         )
#         return
    
#     if input_code == session.email_code:
#         # Code is correct - set user as active in database
#         db = get_db()
#         try:
#             if set_user_active_status(db, session.username, True):
#                 # Mark authentication time (start of 20-minute timer)
#                 session.authenticated_at = datetime.now()
#                 session.last_activity = datetime.now()
#                 user_states[user_id] = UserState.AUTHENTICATED
                
#                 # Reset email attempts
#                 login_attempts[user_id]["email_attempts"] = 0
                
#                 logger.info(f"User {user_id} ({session.username}) successfully authenticated and set active")
                
#                 # Send success message
#                 await update.message.reply_text("اعتبارسنجی با موفقیت انجام شد")
                
#                 # Send personalized welcome message
#                 user_name = session.user_name or "کاربر"
#                 await update.message.reply_text(f"سلام {user_name} عزیز چطور میتونم کمکتون کنم؟")
#             else:
#                 await update.message.reply_text("خطا در ورود به سیستم. لطفاً دوباره تلاش کنید.")
#                 await start_command(update, context)
#         except Exception as e:
#             logger.error(f"Error setting user active: {e}")
#             await update.message.reply_text("خطا در ورود به سیستم. لطفاً دوباره تلاش کنید.")
#         finally:
#             db.close()
        
#     else:
#         # Code is incorrect
#         login_attempts[user_id]["email_attempts"] += 1
        
#         if login_attempts[user_id]["email_attempts"] >= MAX_LOGIN_ATTEMPTS:
#             await update.message.reply_text("شما بیش از 3 بار کد را اشتباه وارد کرده اید. مجدداً باید وارد سیستم شوید.")
#             await start_command(update, context)
#         else:
#             keyboard = [[InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")]]
#             reply_markup = InlineKeyboardMarkup(keyboard)
#             await update.message.reply_text(
#                 "کد وارد شده نادرست است!",
#                 reply_markup=reply_markup
#             )

# async def resend_email_code(query, context):
#     """Resend email verification code"""
#     user_id = query.from_user.id
    
#     if user_id not in user_sessions:
#         await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً دوباره شروع کنید.")
#         return
    
#     session = user_sessions[user_id]
    
#     # Reset email attempts for resend
#     login_attempts[user_id]["email_attempts"] = 0
    
#     # Send new verification code with auto-expiry timer
#     if await send_verification_code(user_id, session, context):
#         await query.edit_message_text("کد ارسالی به ایمیل سازمانی را وارد کنید:\n\n⏰ کد تا 30 ثانیه معتبر است")
#         user_states[user_id] = UserState.EMAIL_CODE_INPUT
#     else:
#         await query.edit_message_text("خطا در ارسال ایمیل. لطفاً دوباره تلاش کنید.")

# async def new_chat(query, context):
#     """Start new chat session"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} starting new chat")
    
#     if user_id in user_sessions:
#         # Generate new session ID for chat history
#         user_sessions[user_id].session_id = str(uuid.uuid4())
#         user_sessions[user_id].last_activity = datetime.now()
    
#     await query.edit_message_text("چطور میتونم کمکتون کنم؟")
#     user_states[user_id] = UserState.AUTHENTICATED

# async def logout(query, context):
#     """Logout user"""
#     user_id = query.from_user.id
#     logger.info(f"User {user_id} logging out")
    
#     # Set user as inactive in database
#     if user_id in user_sessions:
#         session = user_sessions[user_id]
#         if session.username:
#             db = get_db()
#             try:
#                 set_user_active_status(db, session.username, False)
#                 logger.info(f"Set user {session.username} as inactive")
#             except:
#                 pass
#             finally:
#                 db.close()
    
#     # Clean up session
#     cleanup_user_session(user_id)
    
#     await start_command_inline(query, context)

# async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle all text messages based on user state"""
#     user_id = update.effective_user.id
#     message_text = update.message.text
    
#     # Check if user has active session
#     if user_id not in user_sessions or user_id not in user_states:
#         await update.message.reply_text("لطفاً ابتدا /start را بزنید.")
#         return
    
#     session = user_sessions[user_id]
    
#     # Check for 20-minute timeout from authentication time (not last activity)
#     if session.authenticated_at:
#         timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
#         time_since_auth = (datetime.now() - session.authenticated_at).total_seconds()
        
#         if time_since_auth > timeout_seconds:
#             # Session expired - logout user from database
#             db = get_db()
#             try:
#                 set_user_active_status(db, session.username, False)
#                 logger.info(f"Auto-logged out user {session.username} after 20 minutes")
#             except:
#                 pass
#             finally:
#                 db.close()
                
#             await update.message.reply_text(f"فرصت استفاده از ربات {SESSION_TIMEOUT_MINUTES} دقیقه است. در صورت استفاده مجدد باید دوباره ورود کنی.")
#             await start_command(update, context)
#             return
    
#     # Update last activity for authenticated users only
#     if session.authenticated_at:
#         session.last_activity = datetime.now()
    
#     state = user_states[user_id]
    
#     try:
#         if state == UserState.USERNAME_INPUT:
#             await handle_username_input(update, context)
#         elif state == UserState.EMAIL_CODE_INPUT:
#             await handle_email_code_input(update, context)
#         elif state == UserState.AUTHENTICATED:
#             await handle_chat_message(update, context)
#     except Exception as e:
#         logger.error(f"Error handling message for user {user_id}: {e}")
#         await update.message.reply_text("خطایی رخ داد. لطفاً دوباره تلاش کنید یا /start را بزنید.")

# async def handle_chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle chat messages with AI after authentication"""
#     user_id = update.effective_user.id
#     message_text = update.message.text.strip()
    
#     session = user_sessions[user_id]
#     session.last_activity = datetime.now()
    
#     logger.info(f"User {user_id} sent message: {message_text[:50]}...")
    
#     try:
#         # Show typing indicator
#         await context.bot.send_chat_action(chat_id=user_id, action="typing")
        
#         # Get AI response using existing RAG system
#         response = get_answer(message_text, session.session_id, session.db_user_id)
        
#         # Create buttons for each response
#         keyboard = [
#             [InlineKeyboardButton("گفتگوی جدید", callback_data="new_chat"),
#              InlineKeyboardButton("خروج از حساب کاربری", callback_data="logout")]
#         ]
#         reply_markup = InlineKeyboardMarkup(keyboard)
        
#         await update.message.reply_text(response, reply_markup=reply_markup)
        
#     except Exception as e:
#         logger.error(f"Error getting AI response for user {user_id}: {e}")
#         await update.message.reply_text("خطایی در پردازش درخواست شما رخ داد. لطفاً دوباره تلاش کنید.")

# async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     """Handle errors"""
#     logger.error(f"Update {update} caused error {context.error}")

# def test_outlook_connection():
#     """Test if Outlook is available and working"""
#     try:
#         logger.info("Testing Outlook connection...")
#         # Initialize COM for this thread
#         pythoncom.CoInitialize()
        
#         outlook = win32com.client.Dispatch("Outlook.Application")
#         logger.info("✓ Outlook connection test successful")
        
#         # Test creating a mail item without sending
#         try:
#             mail = outlook.CreateItem(0)
#             mail.Subject = "Test Email Creation"
#             mail.Body = "Test email body"
#             logger.info("✓ Email creation test successful")
#         except Exception as mail_error:
#             logger.error(f"✗ Email creation test failed: {mail_error}")
#             return False
        
#         return True
#     except Exception as e:
#         logger.error(f"✗ Outlook connection test failed: {e}")
#         logger.error(f"Error type: {type(e).__name__}")
#         return False
#     finally:
#         try:
#             pythoncom.CoUninitialize()
#         except:
#             pass

# def test_email_sending():
#     """Test sending a real email"""
#     test_email = "test@example.com"  # Change this to a real email for testing
#     test_code = "12345"
    
#     logger.info(f"Testing email sending to {test_email}")
#     result = send_email_code_outlook(test_email, test_code)
    
#     if result:
#         logger.info("✓ Email sending test successful")
#     else:
#         logger.error("✗ Email sending test failed")
    
#     return result

# def main():
#     """Start the bot"""
#     logger.info("Initializing Telegram bot...")
    
#     # Test Outlook connection first
#     logger.info("Testing Outlook connection...")
#     if not test_outlook_connection():
#         logger.error("Outlook is not available. Please ensure Microsoft Outlook is installed and configured.")
#         logger.error("Common issues:")
#         logger.error("1. Microsoft Outlook is not installed")
#         logger.error("2. Outlook is not configured with an email account")
#         logger.error("3. Outlook needs to be opened at least once")
#         logger.error("4. pywin32 is not installed correctly")
#         return
    
#     # Validate configuration
#     if not BOT_TOKEN:
#         logger.error("Missing required configuration. Check TELEGRAM_BOT_TOKEN environment variable.")
#         return
    
#     logger.info("All tests passed. Starting bot...")
    
#     # Create application
#     app = Application.builder().token(BOT_TOKEN).build()
    
#     # Add handlers
#     app.add_handler(CommandHandler("start", start_command))
#     app.add_handler(CallbackQueryHandler(button_callback))
#     app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
#     # Add error handler
#     app.add_error_handler(error_handler)
    
#     # Start the bot
#     logger.info("Starting Telegram bot with Outlook integration...")
#     logger.info("Bot is ready to receive messages!")
#     app.run_polling()

# if __name__ == "__main__":
#     main()


# -------------------------------------------------------------------------------------------



import asyncio
import logging
import os
import random
import time
import re
from datetime import datetime, timedelta
from typing import Dict, Optional
import uuid
from dotenv import load_dotenv

# Windows-specific imports for Outlook
import win32com.client
import pythoncom

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from sqlalchemy.orm import Session

from database2 import SessionLocal, User
from main7 import get_answer

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configuration from environment variables
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
SESSION_TIMEOUT_MINUTES = int(os.getenv("SESSION_TIMEOUT_MINUTES", "20"))
MAX_LOGIN_ATTEMPTS = int(os.getenv("MAX_LOGIN_ATTEMPTS", "3"))

# Validate required environment variables
if not BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN must be set in environment variables")

# User session states
class UserState:
    START = "start"
    PANEL_SELECTION = "panel_selection"
    USERNAME_INPUT = "username_input"
    EMAIL_CODE_INPUT = "email_code_input"
    AUTHENTICATED = "authenticated"

# Global user sessions management
user_sessions = {}  # user_id -> session_info
user_states = {}    # user_id -> current_state
login_attempts = {} # user_id -> {"email_attempts": int}

class TelegramBotSession:
    def __init__(self, user_id: int):
        self.user_id = user_id
        self.username = None
        self.user_name = None  # Name extracted from username (part after dot)
        self.email_code = None
        self.code_sent_time = None  # Time when code was sent
        self.code_timer_job = None  # Job for auto-expiring code
        self.session_id = str(uuid.uuid4())
        self.db_user_id = None
        self.last_activity = datetime.now()
        self.authenticated_at = None  # Time when user completed authentication

def get_db():
    return SessionLocal()

def validate_and_format_username(username: str) -> tuple[bool, str, str]:
    """
    Validate username format and return formatted version
    Returns: (is_valid, formatted_username, error_message)
    """
    # Remove any spaces
    username = username.strip()
    
    # Check if username contains exactly one dot
    if username.count('.') != 1:
        return False, "", "نام کاربری نادرست است!"
    
    # Check if username contains only English letters and one dot
    if not re.match(r'^[a-zA-Z]+\.[a-zA-Z]+$', username):
        return False, "", "نام کاربری نادرست است!"
    
    # Split username by dot
    parts = username.split('.')
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return False, "", "نام کاربری نادرست است!"
    
    # Format: first part first letter uppercase, second part first letter lowercase
    lastname = parts[0].lower().capitalize()  # First letter uppercase, rest lowercase
    firstname = parts[1].lower()  # All lowercase
    
    formatted_username = f"{lastname}.{firstname}"
    
    return True, formatted_username, ""

def set_user_active_status(db: Session, username: str, is_active: bool) -> bool:
    """Set user active status in database"""
    try:
        user = db.query(User).filter(User.username == username).first()
        if user:
            user.is_active = is_active
            db.commit()
            return True
        return False
    except Exception as e:
        logger.error(f"Error setting user active status: {e}")
        return False

def check_user_active_elsewhere(db: Session, username: str) -> bool:
    """Check if user is already active on another device"""
    try:
        user = db.query(User).filter(User.username == username).first()
        return user and user.is_active
    except Exception as e:
        logger.error(f"Error checking user active status: {e}")
        return False

def send_email_code_outlook(email: str, code: str) -> bool:
    """Send verification code using local Outlook application via pywin32"""
    try:
        logger.info(f"Initializing COM for email to {email}")
        # Initialize COM for this thread
        pythoncom.CoInitialize()
        
        logger.info("Creating Outlook application object")
        # Create Outlook application object
        outlook = win32com.client.Dispatch("Outlook.Application")
        
        logger.info("Creating mail item")
        # Create mail item
        mail = outlook.CreateItem(0)  # 0 = olMailItem
        
        # Set email properties
        mail.To = email
        mail.Subject = "Monenco AI Assistant - کد تایید اعتبارسنجی چت‌بات"
        mail.Body = f"کد تایید اعتبارسنجی جهت استفاده از سرویس چت‌بات موننکو: {code}"
        
        logger.info(f"Sending email to {email}")
        # Send the email
        mail.Send()
        
        logger.info(f"Email sent successfully to {email} via Outlook")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email via Outlook to {email}: {e}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error(f"Error details: {str(e)}")
        return False
    finally:
        # Clean up COM
        try:
            logger.info("Cleaning up COM")
            pythoncom.CoUninitialize()
        except Exception as cleanup_error:
            logger.error(f"Error during COM cleanup: {cleanup_error}")

async def send_email_code(email: str, code: str) -> bool:
    """Async wrapper for sending email code"""
    try:
        logger.info(f"Starting async email send to {email}")
        # Run the synchronous Outlook function in a thread to avoid blocking
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, send_email_code_outlook, email, code)
        logger.info(f"Async email send result: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in async email wrapper: {e}")
        return False

async def auto_expire_code_callback(context: ContextTypes.DEFAULT_TYPE):
    """Automatically expire verification code after 30 seconds"""
    job_data = context.job.data
    user_id = job_data['user_id']
    chat_id = job_data['chat_id']
    
    logger.info(f"Auto-expire timer triggered for user {user_id}")
    
    # Check if user session still exists and code hasn't been used
    if user_id in user_sessions and user_id in user_states:
        if user_states[user_id] == UserState.EMAIL_CODE_INPUT:
            session = user_sessions[user_id]
            
            # Double-check if code has actually expired
            if is_code_expired(session):
                logger.info(f"Code has expired for user {user_id}, sending expiry message")
                
                # Send expiry message with resend button
                keyboard = [
                    [InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")],
                    [InlineKeyboardButton("نام کاربری را اشتباه وارد کرده ام!", callback_data="wrong_username")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                try:
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text="اعتبار کد اعتبارسنجی به پایان رسید. لطفا دوباره تلاش کنید",
                        reply_markup=reply_markup
                    )
                    logger.info(f"Auto-expired code message sent for user {user_id}")
                except Exception as e:
                    logger.error(f"Error sending auto-expire message to user {user_id}: {e}")
            else:
                logger.info(f"Code has not expired yet for user {user_id}")
        else:
            logger.info(f"User {user_id} is no longer in EMAIL_CODE_INPUT state")
    else:
        logger.info(f"User {user_id} session no longer exists")

async def send_verification_code(user_id: int, session: TelegramBotSession, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Send verification code and start auto-expiry timer"""
    try:
        # Generate email verification code
        code = ''.join([str(random.randint(1, 9)) for _ in range(5)])
        session.email_code = code
        session.code_sent_time = datetime.now()
        
        logger.info(f"Generated code {code} for user {user_id}")
        
        # Cancel any existing timer
        if session.code_timer_job:
            logger.info(f"Cancelling existing timer for user {user_id}")
            session.code_timer_job.schedule_removal()
        
        # Send verification email using local Outlook
        email = f"{session.username}@monencogroup.com"
        logger.info(f"Attempting to send email to {email}")
        
        email_sent = await send_email_code(email, code)
        
        if email_sent:
            logger.info(f"Email sent successfully to {email}")
            
            # Schedule timer after email is confirmed sent
            try:
                logger.info(f"Scheduling 30-second timer for user {user_id}")
                session.code_timer_job = context.job_queue.run_once(
                    auto_expire_code_callback,
                    when=30,
                    data={'user_id': user_id, 'chat_id': user_id}
                )
                logger.info(f"Timer scheduled successfully for user {user_id}")
            except Exception as timer_error:
                logger.error(f"Failed to schedule timer for user {user_id}: {timer_error}")
                # Continue without timer - not critical but log the issue
            
            return True
        else:
            logger.error(f"Failed to send email to {email}")
            return False
            
    except Exception as e:
        logger.error(f"Error in send_verification_code for user {user_id}: {e}")
        return False

def is_code_expired(session: TelegramBotSession) -> bool:
    """Check if verification code has expired (30 seconds)"""
    if not session.code_sent_time:
        return True
    return (datetime.now() - session.code_sent_time).total_seconds() > 30

async def cleanup_inactive_sessions():
    """Clean up sessions that have been inactive for more than configured timeout"""
    current_time = datetime.now()
    timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
    inactive_users = []
    
    for user_id, session in user_sessions.items():
        if session.authenticated_at and (current_time - session.last_activity).total_seconds() > timeout_seconds:
            inactive_users.append(user_id)
    
    for user_id in inactive_users:
        if user_id in user_sessions:
            del user_sessions[user_id]
        if user_id in user_states:
            del user_states[user_id]
        if user_id in login_attempts:
            del login_attempts[user_id]
        logger.info(f"Cleaned up inactive session for user {user_id}")

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user_id = update.effective_user.id
    logger.info(f"User {user_id} started the bot")
    
    # If user has existing session, logout from database
    if user_id in user_sessions:
        old_session = user_sessions[user_id]
        if old_session.username:
            db = get_db()
            try:
                set_user_active_status(db, old_session.username, False)
                logger.info(f"Logged out user {old_session.username} due to /start command")
            except:
                pass
            finally:
                db.close()
    
    # Clean up any existing session
    cleanup_user_session(user_id)
    
    # Initialize new session
    user_sessions[user_id] = TelegramBotSession(user_id)
    user_states[user_id] = UserState.PANEL_SELECTION
    login_attempts[user_id] = {"email_attempts": 0}  # Only email attempts now
    
    # Send welcome message
    welcome_text = "من دستیار هوشمند منابع انسانی موننکو هستم. برای ارتباط با من ابتدا باید به سیستم ورود کنید:"
    
    keyboard = [
        [InlineKeyboardButton("پنل کارمندان", callback_data="employee_panel")],
        [InlineKeyboardButton("پنل مشتریان", callback_data="customer_panel")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(welcome_text, reply_markup=reply_markup)

def cleanup_user_session(user_id: int):
    """Clean up all session data for a specific user"""
    if user_id in user_sessions:
        session = user_sessions[user_id]
        # Cancel any active timer jobs
        if session.code_timer_job:
            session.code_timer_job.schedule_removal()
        del user_sessions[user_id]
    if user_id in user_states:
        del user_states[user_id]
    if user_id in login_attempts:
        del login_attempts[user_id]

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks"""
    query = update.callback_query
    user_id = query.from_user.id
    data = query.data
    
    try:
        await query.answer()
        logger.info(f"User {user_id} clicked button: {data}")
        
        if data == "employee_panel":
            if user_id not in user_sessions:
                await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً /start را بزنید.")
                return
            user_states[user_id] = UserState.USERNAME_INPUT
            await query.edit_message_text("نام کاربری را وارد کنید:")
            
        elif data == "customer_panel":
            keyboard = [[InlineKeyboardButton("بازگشت", callback_data="back_to_start")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(
                "این پنل در حال حاضر در دسترس نیست.",
                reply_markup=reply_markup
            )
            
        elif data == "back_to_start":
            await start_command_inline(query, context)
            
        elif data == "resend_code":
            await resend_email_code(query, context)
            
        elif data == "wrong_username":
            await wrong_username_callback(query, context)
            
        elif data == "new_chat":
            await new_chat(query, context)
            
        elif data == "logout":
            await logout(query, context)
            
    except Exception as e:
        logger.error(f"Error in button callback: {e}")
        try:
            await query.message.reply_text("خطا در پردازش درخواست. لطفاً دوباره تلاش کنید.")
        except:
            pass

async def start_command_inline(query, context):
    """Restart the bot flow from inline button"""
    user_id = query.from_user.id
    logger.info(f"User {user_id} restarting from inline button")
    
    # Reset session
    cleanup_user_session(user_id)
    
    user_sessions[user_id] = TelegramBotSession(user_id)
    user_states[user_id] = UserState.PANEL_SELECTION
    login_attempts[user_id] = {"email_attempts": 0}  # Only email attempts now
    
    welcome_text = "من دستیار هوشمند منابع انسانی موننکو هستم. برای ارتباط با من ابتدا باید به سیستم ورود کنید:"
    
    keyboard = [
        [InlineKeyboardButton("پنل کارمندان", callback_data="employee_panel")],
        [InlineKeyboardButton("پنل مشتریان", callback_data="customer_panel")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(welcome_text, reply_markup=reply_markup)

async def handle_username_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle username input with validation and single-device check"""
    user_id = update.effective_user.id
    username = update.message.text.strip()
    
    logger.info(f"User {user_id} entered username: {username}")
    
    # Validate and format username
    is_valid, formatted_username, error_message = validate_and_format_username(username)
    
    if not is_valid:
        logger.info(f"Invalid username format for user {user_id}: {username}")
        await update.message.reply_text(f"{error_message}\nنام کاربری را وارد کنید:")
        return
    
    logger.info(f"Username formatted from '{username}' to '{formatted_username}'")
    
    # Extract name from formatted username (part after the dot)
    name_part = formatted_username.split('.')[1]
    user_sessions[user_id].user_name = name_part
    user_sessions[user_id].username = formatted_username
    
    # Check if user is already active on another device
    db = get_db()
    try:
        logger.info(f"Checking if user {formatted_username} is active elsewhere")
        if check_user_active_elsewhere(db, formatted_username):
            logger.info(f"User {formatted_username} is already active on another device")
            await update.message.reply_text("شما با دستگاه دیگری در ربات فعال هستید.\nنام کاربری را وارد کنید:")
            return
        
        logger.info(f"User {formatted_username} is not active elsewhere")
        
        # Check if user exists in database but DON'T create yet - only check existence
        user_record = db.query(User).filter(User.username == formatted_username).first()
        if user_record:
            logger.info(f"Found existing user: {formatted_username} with ID: {user_record.id}")
            user_sessions[user_id].db_user_id = user_record.id
        else:
            logger.info(f"User {formatted_username} does not exist - will create after email verification")
            user_sessions[user_id].db_user_id = None  # Will create after verification
        
        # Send verification code
        logger.info(f"Attempting to send verification code for user {formatted_username}")
        
        if await send_verification_code(user_id, user_sessions[user_id], context):
            logger.info(f"Verification code sent successfully for user {formatted_username}")
            
            # Send message with timer notice and buttons
            keyboard = [
                [InlineKeyboardButton("نام کاربری را اشتباه وارد کرده ام!", callback_data="wrong_username")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "کد ارسالی به ایمیل سازمانی را وارد کنید:\n\n⏰ کد تا 30 ثانیه معتبر است",
                reply_markup=reply_markup
            )
            user_states[user_id] = UserState.EMAIL_CODE_INPUT
        else:
            logger.error(f"Failed to send verification code for user {formatted_username}")
            await update.message.reply_text("خطا در ارسال ایمیل تایید. لطفاً دوباره تلاش کنید.\nنام کاربری را وارد کنید:")
            # Don't change state, let user try again with same username
            
    except Exception as e:
        logger.error(f"Database error during username validation for {formatted_username}: {e}")
        await update.message.reply_text("خطا در ارسال ایمیل. لطفاً دوباره تلاش کنید.\nنام کاربری را وارد کنید:")
        # Don't change state, let user try again
    finally:
        db.close()

async def handle_email_code_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle email verification code input"""
    user_id = update.effective_user.id
    input_code = update.message.text.strip()
    
    if user_id not in user_sessions:
        await update.message.reply_text("خطا: جلسه یافت نشد. لطفاً /start را بزنید.")
        return
    
    session = user_sessions[user_id]
    
    # Cancel the auto-expiry timer since user is interacting
    if session.code_timer_job:
        session.code_timer_job.schedule_removal()
        session.code_timer_job = None
    
    # Check if code has expired
    if is_code_expired(session):
        keyboard = [
            [InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")],
            [InlineKeyboardButton("نام کاربری را اشتباه وارد کرده ام!", callback_data="wrong_username")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "اعتبار کد اعتبارسنجی به پایان رسید. لطفا دوباره تلاش کنید",
            reply_markup=reply_markup
        )
        return
    
    if input_code == session.email_code:
        # Code is correct - NOW create user in database if needed
        db = get_db()
        try:
            # Check if user exists, create if not (this is where we actually create the user)
            user_record = db.query(User).filter(User.username == session.username).first()
            if not user_record:
                logger.info(f"Creating new user after successful verification: {session.username}")
                user_record = User(
                    username=session.username,
                    role="user",
                    is_active=False,  # Will be set to True below
                    last_interaction_data=datetime.utcnow()
                )
                db.add(user_record)
                db.commit()
                db.refresh(user_record)
                logger.info(f"Created new user: {session.username} with ID: {user_record.id}")
                session.db_user_id = user_record.id
            
            # Set user as active in database
            if set_user_active_status(db, session.username, True):
                # Mark authentication time (start of 20-minute timer)
                session.authenticated_at = datetime.now()
                session.last_activity = datetime.now()
                user_states[user_id] = UserState.AUTHENTICATED
                
                # Reset email attempts
                login_attempts[user_id]["email_attempts"] = 0
                
                logger.info(f"User {user_id} ({session.username}) successfully authenticated and set active")
                
                # Send success message
                await update.message.reply_text("اعتبارسنجی با موفقیت انجام شد")
                
                # Send personalized welcome message with logout button
                user_name = session.user_name or "کاربر"
                keyboard = [[InlineKeyboardButton("خروج از حساب کاربری", callback_data="logout")]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    f"سلام {user_name} عزیز چطور میتونم کمکتون کنم؟",
                    reply_markup=reply_markup
                )
            else:
                await update.message.reply_text("خطا در ورود به سیستم. لطفاً دوباره تلاش کنید.")
                await start_command(update, context)
        except Exception as e:
            logger.error(f"Error setting user active: {e}")
            await update.message.reply_text("خطا در ورود به سیستم. لطفاً دوباره تلاش کنید.")
        finally:
            db.close()
        
    else:
        # Code is incorrect
        login_attempts[user_id]["email_attempts"] += 1
        
        if login_attempts[user_id]["email_attempts"] >= MAX_LOGIN_ATTEMPTS:
            await update.message.reply_text("شما بیش از 3 بار کد را اشتباه وارد کرده اید. مجدداً باید وارد سیستم شوید.")
            await start_command(update, context)
        else:
            keyboard = [
                [InlineKeyboardButton("ارسال مجدد کد", callback_data="resend_code")],
                [InlineKeyboardButton("نام کاربری را اشتباه وارد کرده ام!", callback_data="wrong_username")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(
                "کد وارد شده نادرست است!",
                reply_markup=reply_markup
            )

async def resend_email_code(query, context):
    """Resend email verification code"""
    user_id = query.from_user.id
    
    if user_id not in user_sessions:
        await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً دوباره شروع کنید.")
        return
    
    session = user_sessions[user_id]
    
    # Reset email attempts for resend
    login_attempts[user_id]["email_attempts"] = 0
    
    # Send new verification code with auto-expiry timer
    if await send_verification_code(user_id, session, context):
        keyboard = [
            [InlineKeyboardButton("نام کاربری را اشتباه وارد کرده ام!", callback_data="wrong_username")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "کد ارسالی به ایمیل سازمانی را وارد کنید:\n\n⏰ کد تا 30 ثانیه معتبر است",
            reply_markup=reply_markup
        )
        user_states[user_id] = UserState.EMAIL_CODE_INPUT
    else:
        await query.edit_message_text("خطا در ارسال ایمیل. لطفاً دوباره تلاش کنید.")

async def wrong_username_callback(query, context):
    """Handle wrong username button click"""
    user_id = query.from_user.id
    
    if user_id not in user_sessions:
        await query.edit_message_text("خطا: جلسه یافت نشد. لطفاً دوباره شروع کنید.")
        return
    
    session = user_sessions[user_id]
    
    # Cancel any active timer jobs
    if session.code_timer_job:
        session.code_timer_job.schedule_removal()
        session.code_timer_job = None
    
    # Reset session data but keep the session
    session.username = None
    session.user_name = None
    session.email_code = None
    session.code_sent_time = None
    session.db_user_id = None
    
    # Reset login attempts
    login_attempts[user_id]["email_attempts"] = 0
    
    # Return to username input state
    user_states[user_id] = UserState.USERNAME_INPUT
    
    await query.edit_message_text("نام کاربری را وارد کنید:")
    logger.info(f"User {user_id} returned to username input")

async def new_chat(query, context):
    """Start new chat session"""
    user_id = query.from_user.id
    logger.info(f"User {user_id} starting new chat")
    
    if user_id in user_sessions:
        # Generate new session ID for chat history
        user_sessions[user_id].session_id = str(uuid.uuid4())
        user_sessions[user_id].last_activity = datetime.now()
    
    await query.edit_message_text("چطور میتونم کمکتون کنم؟")
    user_states[user_id] = UserState.AUTHENTICATED

async def logout(query, context):
    """Logout user"""
    user_id = query.from_user.id
    logger.info(f"User {user_id} logging out")
    
    # Set user as inactive in database
    if user_id in user_sessions:
        session = user_sessions[user_id]
        if session.username:
            db = get_db()
            try:
                set_user_active_status(db, session.username, False)
                logger.info(f"Set user {session.username} as inactive")
            except:
                pass
            finally:
                db.close()
    
    # Clean up session
    cleanup_user_session(user_id)
    
    await start_command_inline(query, context)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all text messages based on user state"""
    user_id = update.effective_user.id
    message_text = update.message.text
    
    # Check if user has active session
    if user_id not in user_sessions or user_id not in user_states:
        await update.message.reply_text("لطفاً ابتدا /start را بزنید.")
        return
    
    session = user_sessions[user_id]
    
    # Check for 20-minute timeout from authentication time (not last activity)
    if session.authenticated_at:
        timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
        time_since_auth = (datetime.now() - session.authenticated_at).total_seconds()
        
        if time_since_auth > timeout_seconds:
            # Session expired - logout user from database
            db = get_db()
            try:
                set_user_active_status(db, session.username, False)
                logger.info(f"Auto-logged out user {session.username} after 20 minutes")
            except:
                pass
            finally:
                db.close()
                
            await update.message.reply_text(f"فرصت استفاده از ربات {SESSION_TIMEOUT_MINUTES} دقیقه است. در صورت استفاده مجدد باید دوباره ورود کنی.")
            await start_command(update, context)
            return
    
    # Update last activity for authenticated users only
    if session.authenticated_at:
        session.last_activity = datetime.now()
    
    state = user_states[user_id]
    
    try:
        if state == UserState.USERNAME_INPUT:
            await handle_username_input(update, context)
        elif state == UserState.EMAIL_CODE_INPUT:
            await handle_email_code_input(update, context)
        elif state == UserState.AUTHENTICATED:
            await handle_chat_message(update, context)
    except Exception as e:
        logger.error(f"Error handling message for user {user_id}: {e}")
        await update.message.reply_text("خطایی رخ داد. لطفاً دوباره تلاش کنید یا /start را بزنید.")

async def handle_chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle chat messages with AI after authentication"""
    user_id = update.effective_user.id
    message_text = update.message.text.strip()
    
    session = user_sessions[user_id]
    session.last_activity = datetime.now()
    
    logger.info(f"User {user_id} sent message: {message_text[:50]}...")
    
    try:
        # Show typing indicator
        await context.bot.send_chat_action(chat_id=user_id, action="typing")
        
        # Get AI response using existing RAG system
        response = get_answer(message_text, session.session_id, session.db_user_id)
        
        # Create buttons for each response
        keyboard = [
            [InlineKeyboardButton("گفتگوی جدید", callback_data="new_chat"),
             InlineKeyboardButton("خروج از حساب کاربری", callback_data="logout")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(response, reply_markup=reply_markup)
        
    except Exception as e:
        logger.error(f"Error getting AI response for user {user_id}: {e}")
        await update.message.reply_text("خطایی در پردازش درخواست شما رخ داد. لطفاً دوباره تلاش کنید.")

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")

def test_outlook_connection():
    """Test if Outlook is available and working"""
    try:
        logger.info("Testing Outlook connection...")
        # Initialize COM for this thread
        pythoncom.CoInitialize()
        
        outlook = win32com.client.Dispatch("Outlook.Application")
        logger.info("✓ Outlook connection test successful")
        
        # Test creating a mail item without sending
        try:
            mail = outlook.CreateItem(0)
            mail.Subject = "Test Email Creation"
            mail.Body = "Test email body"
            logger.info("✓ Email creation test successful")
        except Exception as mail_error:
            logger.error(f"✗ Email creation test failed: {mail_error}")
            return False
        
        return True
    except Exception as e:
        logger.error(f"✗ Outlook connection test failed: {e}")
        logger.error(f"Error type: {type(e).__name__}")
        return False
    finally:
        try:
            pythoncom.CoUninitialize()
        except:
            pass

def test_email_sending():
    """Test sending a real email"""
    test_email = "test@example.com"  # Change this to a real email for testing
    test_code = "12345"
    
    logger.info(f"Testing email sending to {test_email}")
    result = send_email_code_outlook(test_email, test_code)
    
    if result:
        logger.info("✓ Email sending test successful")
    else:
        logger.error("✗ Email sending test failed")
    
    return result

def main():
    """Start the bot"""
    logger.info("Initializing Telegram bot...")
    
    # Test Outlook connection first
    logger.info("Testing Outlook connection...")
    if not test_outlook_connection():
        logger.error("Outlook is not available. Please ensure Microsoft Outlook is installed and configured.")
        logger.error("Common issues:")
        logger.error("1. Microsoft Outlook is not installed")
        logger.error("2. Outlook is not configured with an email account")
        logger.error("3. Outlook needs to be opened at least once")
        logger.error("4. pywin32 is not installed correctly")
        return
    
    # Validate configuration
    if not BOT_TOKEN:
        logger.error("Missing required configuration. Check TELEGRAM_BOT_TOKEN environment variable.")
        return
    
    logger.info("All tests passed. Starting bot...")
    
    # Create application
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Add error handler
    app.add_error_handler(error_handler)
    
    # Start the bot
    logger.info("Starting Telegram bot with Outlook integration...")
    logger.info("Bot is ready to receive messages!")
    app.run_polling()

if __name__ == "__main__":
    main()