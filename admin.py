# from fastapi import FastAPI, Depends, HTTPException, status, Request, Form
# from sqlalchemy.orm import Session
# from database import SessionLocal, User
# from typing import List, Optional
# from pydantic import BaseModel
# from utils import verify_password, get_password_hash, create_access_token
# from jose import JWTError, jwt
# from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
# from datetime import timedelta
# import logging
# from datetime import datetime
# import pytz
# from sqlalchemy.orm import Session
# from fastapi import HTTPException
# from main2 import get_answer  # Add this import
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel
# from typing import Annotated
# logging.basicConfig(level = logging.DEBUG)
# logger = logging.getLogger(__name__)
# app = FastAPI()

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # In production, replace with your frontend origin
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# class Token(BaseModel):
#     access_token: str
#     token_type: str

# # class UserCreate(BaseModel):
# #     username: str
# #     password: str
# #     role: str = "user"
# # class UserCreate(BaseModel):
# #     username: str = Form(description="The username of the user")
# #     password: str = Form(description="The password of the user" , type= "password")
# #     role: str = Form(default="user", description="The role of the user")

# class UserResponse(BaseModel):
#     id: int
#     username: str
#     is_active: bool
#     role: str

#     class Config:
#         from_attributes = True

# # Secret key and algorithm (imported from auth_utils.py)
# SECRET_KEY = "Amin1998@"  # Use the same key as in auth_utils.py
# ALGORITHM = "HS256"

# async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Could not validate credentials",
#         headers={"WWW-Authenticate": "Bearer"},
#     )
#     try:
#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#         username: str = payload.get("sub")
#         if username is None:
#             raise credentials_exception
#     except JWTError:
#         raise credentials_exception
#     user = db.query(User).filter(User.username == username).first()
#     if user is None:
#         raise credentials_exception
#     return user

# def admin_required(current_user: User = Depends(get_current_user)):
#     if current_user.role != "admin":
#         raise HTTPException(status_code=403, detail="Access denied: Admins only")
#     return current_user                

# # Define Iran Standard Time
# IRAN_TZ = pytz.timezone("Asia/Tehran")

# def check_message_limit(user: User, db: Session) -> bool:
#     # Convert the current time to Iran Standard Time
#     today_iran_time = datetime.now(IRAN_TZ).date()

#     # Convert the last interaction date to Iran Standard Time
#     if user.last_interaction_date:
#         last_interaction_iran_time = user.last_interaction_date.astimezone(IRAN_TZ).date()
#     else:
#         last_interaction_iran_time = today_iran_time

#     # Reset the message count if it's a new day
#     if last_interaction_iran_time != today_iran_time:
#         user.daily_message_count = 0
#         user.last_interaction_date = datetime.now(IRAN_TZ)
#         db.commit()

#     # Check if the user has exceeded the daily limit
#     if user.daily_message_count >= 100:
#         return False  # User has reached their limit

#     # Increment the count and update the last interaction date
#     user.daily_message_count += 1
#     user.last_interaction_date = datetime.now(IRAN_TZ)
#     db.commit()
#     return True  # User is allowed to send a message



# @app.post("/token", response_model=Token)
# async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
#     user = db.query(User).filter(User.username == form_data.username).first()
#     logger.debug(f"User from DB: {user}")
#     if not user or not verify_password(form_data.password, user.hashed_password):
#         logger.debug("User not found.")
#         raise HTTPException(status_code=401, detail="Incorrect username or password")
#     access_token_expires = timedelta(minutes=30)
#     access_token = create_access_token(
#         data={"sub": user.username}, expires_delta=access_token_expires
#     )
#     return {"access_token": access_token, "token_type": "bearer"}


# @app.get("/users", response_model=List[UserResponse])
# def list_users(db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
#     users = db.query(User).all()
#     return users


# @app.get("/users/search", response_model=List[UserResponse])
# def search_users(username: Optional[str] = None, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
#     query = db.query(User)
#     if username:
#         query = query.filter(User.username.contains(username))
#     users = query.all()
#     return users


# @app.get("/users/search", response_model=List[UserResponse])
# def search_users(username: Optional[str] = None, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
#     query = db.query(User)
#     if username:
#         query = query.filter(User.username.contains(username))
#     users = query.all()
#     return users


# @app.post("/users", response_model=UserResponse)
# # def add_user(user: UserCreate, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
# async def add_user(
#     username: Annotated[str, Form()],
#     password: Annotated[str, Form()],
#     role: Annotated[str, Form()] = "user",
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_required)
# ):
#     existing_user = db.query(User).filter(User.username == user.username).first()
#     if existing_user:
#         raise HTTPException(status_code=400, detail="User already exists")
#     hashed_password = get_password_hash(user.password)
#     new_user = User(
#         username=user.username,
#         hashed_password=hashed_password,
#         role=user.role,
#         is_active=True
#     )
#     db.add(new_user)
#     db.commit()
#     db.refresh(new_user)
#     return new_user


# @app.put("/users/{user_id}/status", response_model=UserResponse)
# def update_user_status(user_id: int, is_active: bool, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
#     user = db.query(User).filter(User.id == user_id).first()
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
#     user.is_active = is_active
#     db.commit()
#     db.refresh(user)
#     return user

# @app.delete("/users/{user_id}")
# def delete_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
#     user = db.query(User).filter(User.id == user_id).first()
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
#     db.delete(user)
#     db.commit()
#     return {"detail": f"User '{user.username}' has been deleted."}


# @app.get("/test-db")
# def test_db(db: Session = Depends(get_db)):
#     users = db.query(User).all()
#     return {"user_count": len(users)}


# @app.post("/test-token")
# async def test_token(from_data: OAuth2PasswordRequestForm = Depends()):
#     return {"username": from_data.username, "password": from_data.password}


# @app.get("/users/message-limit")
# def get_message_limit_status(
#     current_user: User = Depends(get_current_user),
#     db: Session = Depends(get_db),
# ):
#     """
#     Endpoint for users to check their current daily message limit status.
#     Returns the number of messages sent today and the daily limit.
#     """
#     today_message_count = current_user.daily_message_count
#     if current_user.role == "admin":
#         # Admin view: Show message limits for all users
#         users = db.query(User).all()
#         return [
#             {
#                 "user_id": user.id,
#                 "username": user.username,
#                 "daily_message_count": user.daily_message_count,
#                 "daily_limit": 100,
#                 "messages_remaining": max(10 - user.daily_message_count, 0)
#             }
#             for user in users
#         ]
#     else:
#         # Regular user view: Show only their own message limit status
#         return {
#             "user_id": current_user.id,
#             "username": current_user.username,
#             "daily_message_count": today_message_count,
#             "daily_limit": 10,
#             "messages_remaining": max(10 - today_message_count, 0)
#         }


# @app.put("/users/{user_id}/reset-message-count")
# def reset_message_count(
#     user_id: int,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_required),
# ):
#     """
#     Admin-only endpoint to reset the daily message count for a specific user.
#     """
#     user = db.query(User).filter(User.id == user_id).first()
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")

#     # Reset the daily message count and update the last interaction date to today
#     user.daily_message_count = 0
#     user.last_interaction_date = datetime.now(IRAN_TZ)  # Reset based on current UTC time
#     db.commit()

#     return {"detail": f"Daily message count for user '{user.username}' has been reset."}




# class MessageRequest(BaseModel):
#     message: str
#     user_id: str
#     session_id: str

# @app.post("/generate-answer")
# async def generate_answer(request: MessageRequest):
#     try:
#         response = get_answer(
#             message_content=request.message,
#             session_id=request.session_id,
#             user_id=request.user_id
#         )
#         return {"response": response}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database2 import SessionLocal, User
from typing import List, Optional
from pydantic import BaseModel
from utils2 import verify_admin_password, create_access_token
from jose import JWTError, jwt
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import timedelta
import pytz
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Token(BaseModel):
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    id: int
    username: str
    is_active: bool
    role: str

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    role: str = "user"

class UserRoleUpdate(BaseModel):
    role: str

# Admin authentication
SECRET_KEY = "Amin1998@"
ALGORITHM = "HS256"

async def get_current_admin(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username != "admin":
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin or admin.role != "admin":
        raise credentials_exception
    return admin

@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    if form_data.username != "admin" or not verify_admin_password(form_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": form_data.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users", response_model=List[UserResponse])
def list_users(db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    users = db.query(User).all()
    return users

@app.get("/users/search", response_model=List[UserResponse])
def search_users(username: Optional[str] = None, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    query = db.query(User)
    if username:
        query = query.filter(User.username.contains(username))
    users = query.all()
    return users

@app.post("/users", response_model=UserResponse)
def add_user(user: UserCreate, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    new_user = User(
        username=user.username,
        role=user.role,
        is_active=True,
        last_interaction_data=datetime.utcnow()
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.put("/users/{user_id}/role", response_model=UserResponse)
def update_user_role(user_id: int, role_update: UserRoleUpdate, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if role_update.role not in ["user", "admin"]:
        raise HTTPException(status_code=400, detail="Invalid role. Must be 'user' or 'admin'")
    
    if user.username == "admin" and role_update.role != "admin":
        raise HTTPException(status_code=400, detail="Cannot change admin role")
    
    user.role = role_update.role
    db.commit()
    db.refresh(user)
    return user

@app.put("/users/{user_id}/status", response_model=UserResponse)
def update_user_status(user_id: int, is_active: bool, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.username == "admin":
        raise HTTPException(status_code=400, detail="Cannot deactivate admin user")
    
    user.is_active = is_active
    if not is_active:
        user.deactivated_at = datetime.utcnow()
    db.commit()
    db.refresh(user)
    return user

@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.username == "admin":
        raise HTTPException(status_code=400, detail="Cannot delete admin user")
    
    db.delete(user)
    db.commit()
    return {"detail": f"User '{user.username}' has been deleted."}

@app.get("/users/message-limit")
def get_message_limit_status(db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    users = db.query(User).all()
    return [
        {
            "user_id": user.id,
            "username": user.username,
            "daily_message_count": user.daily_message_count,
            "daily_limit": 100,
            "messages_remaining": max(100 - user.daily_message_count, 0)
        }
        for user in users
    ]

@app.put("/users/{user_id}/reset-message-count")
def reset_message_count(user_id: int, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.daily_message_count = 0
    user.last_interaction_data = datetime.utcnow()
    db.commit()
    return {"detail": f"Daily message count for user '{user.username}' has been reset."}