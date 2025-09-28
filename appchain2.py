import chainlit as cl
from typing import Optional
from sqlalchemy.orm import Session
from database2 import SessionLocal, User 
import bcrypt
from main7 import get_answer
import asyncio

# from main2 import historytojson
from datetime import datetime
import json
import chainlit as cl
from typing import Optional, Dict
from chainlit.types import ThreadDict
import asyncio
import httpx
#--------------------------------------------------------------
import os.path
import pickle
from typing import Dict, List, Optional
import pytz
import chainlit as cl
import chainlit.data as cl_data
from chainlit.data.utils import queue_until_user_message
from chainlit.element import Element, ElementDict
from chainlit.socket import persist_user_session
from chainlit.step import StepDict
from chainlit.types import (
    Feedback,
    PageInfo,
    PaginatedResponse,
    Pagination,
    ThreadDict,
    ThreadFilter,
)
from literalai.helper import utc_now
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
now = utc_now()

# @cl.password_auth_callback
# def auth_callback(username: str , password: str):
#     db = next(get_db())

#     user = db.query(User).filter(User.username == username).first()
#     # cl.user_session.set('user' , {'id': user.id , 'username': user.username , 'role': user.role})
#     if user and user.is_active and bcrypt.checkpw(password.encode('utf-8'), user.hashed_password.encode('utf-8')):
#         return cl.User(
#             identifier= user.username, metadata={"role": user.role, "provider": "credentials", "user_id": user.id}
#         )
#     else:
#         return None
    
@cl.password_auth_callback
def auth_callback(username: str , password: str):
    system_username = os.getlogin()
    db = next(get_db())
    # await cl.Message(content=f"salam{system_username}").send()
        # Check if user exists in database
    user = db.query(User).filter(User.username == username).first()
    # cl.user_session.set('user' , {'id': user.id , 'username': user.username , 'role': user.role})
    if username == system_username:
        if user and user.is_active:
            return cl.User(
                identifier= user.username, metadata={"role": user.role, "provider": "system", "user_id": user.id}
            )
        elif not user:
                # Create new user with system username if doesn't exist
                new_user = User(
                    username=system_username,
                    role="user",  # Default role
                    is_active=True,
                    last_interaction_data=datetime.utcnow()
                )
                db.add(new_user)
                db.commit()
                db.refresh(new_user)
                user = new_user
            
    elif username == 'admin' and password == 'admin':
        return cl.User(
                identifier= user.username, metadata={"role": user.role, "provider": "system", "user_id": user.id}
            )
thread_history = [
    
]  # type: List[ThreadDict]
deleted_thread_ids = []  # type: List[str]

THREAD_HISTORY_PICKLE_PATH = os.getenv("THREAD_HISTORY_PICKLE_PATH")
if THREAD_HISTORY_PICKLE_PATH and os.path.exists(THREAD_HISTORY_PICKLE_PATH):
    with open(THREAD_HISTORY_PICKLE_PATH, "rb") as f:
        thread_history = pickle.load(f)


async def save_thread_history():
    if THREAD_HISTORY_PICKLE_PATH:
        # Force saving of thread history for reload when server restarts
        await persist_user_session(
            cl.context.session.thread_id, cl.context.session.to_persistable()
        )

        with open(THREAD_HISTORY_PICKLE_PATH, "wb") as out_file:
            pickle.dump(thread_history, out_file)


class TestDataLayer(cl_data.BaseDataLayer):
    def __init__(self):
        super().__init__()
        self.current_user = None
        self.current_user_id = None
        self.current_username = None
        
    async def get_user(self, identifier: str):
        db = next(get_db())
        user = db.query(User).filter(User.username == identifier).first()
        if user:
            self.current_user = user
            self.current_user_id = str(user.id)
            self.current_username = str(user.username)
            return cl.PersistedUser(id= str(user.id), createdAt=now, identifier=user.username)
        else:
            None

    async def create_user(self ,user: cl.User):
        user_id = user.metadata.get("user_id")
        if not user_id:
            return None
        return cl.PersistedUser(id=str(user_id), createdAt=now, identifier=user.identifier)

    async def update_thread(
        self,
        thread_id: str,
        name: Optional[str] = None,
        user_id: Optional[str] = None,
        metadata: Optional[Dict] = None,
        tags: Optional[List[str]] = None,
    ):
        thread = next((t for t in thread_history if t["id"] == thread_id), None)
        if thread:
            if name:
                thread["name"] = name
            if metadata:
                thread["metadata"] = metadata
            if tags:
                thread["tags"] = tags
        else:
            # current_user = cl.user_session.get('user')
            # username = user.identifier
            # await cl.Message(content = f' re: {self.current_username}' ).send()
            # await cl.Message(content = f' re: {current_user.id}' ).send()
            # await cl.Message(content = f' re: {current_user.identifier}' ).send()
            # await cl.Message(content = f' re: {thread_history}' ).send()
        #  db = next(get_db())
        # user = db.query(User).filter(User.username == identifire).first()
            # await cl.Message(content = f' re: {self.current_user_id}' ).send()
            thread_history.append(
                {
                    "id": thread_id,
                    "name": name,
                    "metadata": metadata,
                    "tags": tags,
                    "createdAt": utc_now(),
                    "userId": str(self.current_user_id),
                    "userIdentifier":str(self.current_username),
                    "steps": [],
                }
            )
            # await cl.Message(content = f' re: {thread_history}' ).send()
            # await cl.Message(content = f' re: {[t for t in thread_history if t["userId"] == current_user.id]}' ).send()
    @cl_data.queue_until_user_message()
    async def create_step(self, step_dict: StepDict):
        cl.user_session.set(
            "create_step_counter", cl.user_session.get("create_step_counter") + 1
        )

        thread = next(
            (t for t in thread_history if t["id"] ==step_dict.get("threadId")), None
        )
        if thread:
            thread["steps"].append(step_dict)

    async def get_thread_author(self, thread_id: str):
        return self.current_username

    async def list_threads(
        self, pagination: Pagination, filters: ThreadFilter
    ) -> PaginatedResponse[ThreadDict]:
        return PaginatedResponse(
            data= [t for t in thread_history if t["id"] not in deleted_thread_ids and t["userId"] == str(self.current_user_id)],
            pageInfo=PageInfo(hasNextPage=True, startCursor=None, endCursor=None),
        )

    async def get_thread(self, thread_id: str):
        thread = next((t for t in thread_history if t["id"] == thread_id), None)
        if not thread:
            return None
        thread["steps"] = sorted(thread["steps"], key=lambda x: x["createdAt"])
        return thread

    async def delete_thread(self, thread_id: str):
        deleted_thread_ids.append(thread_id)

    async def delete_feedback(
        self,
        feedback_id: str,
    ) -> bool:
        return True

    async def upsert_feedback(
        self,
        feedback: Feedback,
    ) -> str:
        return ""

    @queue_until_user_message()
    async def create_element(self, element: "Element"):
        pass

    async def get_element(
        self, thread_id: str, element_id: str
    ) -> Optional["ElementDict"]:
        pass

    @queue_until_user_message()
    async def delete_element(self, element_id: str, thread_id: Optional[str] = None):
        pass

    @queue_until_user_message()
    async def update_step(self, step_dict: "StepDict"):
        pass

    @queue_until_user_message()
    async def delete_step(self, step_id: str):
        pass

    async def build_debug_url(self) -> str:
        return ""


cl_data._data_layer = TestDataLayer()


async def send_count():
    create_step_counter = cl.user_session.get("create_step_counter")
    await cl.Message(f"Create step counter: {create_step_counter}").send()

#--------------------------------------------------------------






#--------------------------------------------------
# @cl.on_message
# async def main(message: cl.Message):
#     user_id = cl.user_session.get("user_id")
#     session_id = cl.user_session.get("session_id")

#     # Save the user's message to the database
#     db = next(get_db())
#     user_message = ChatHistory(
#         user_id=user_id,
#         session_id=session_id,
#         message=message.content,
#         is_user=True,
#         timestamp=datetime.utcnow()
#     )
#     db.add(user_message)
#     db.commit()

#     # Get the assistant's response using the RAG system
#     answer = message.content

#     # Send the assistant's response
#     await cl.Message(content=answer).send()

#     # Save the assistant's message to the database
#     assistant_message = ChatHistory(
#         user_id=user_id,
#         session_id=session_id,
#         message=answer,
#         is_user=False,
#         timestamp=datetime.utcnow()
#     )
#     db.add(assistant_message)
#     db.commit()
#--------------------------------------------------
# @cl.on_message
# async def main(message: cl.Message):
    
#     await cl.Message(
#         content = f' re: {message.content}'
        
#     ).send()

from uuid import uuid4
import uuid
def generateUUID():
    return str(uuid4())

@cl.on_chat_start
async def on_chat_start():
   
   
    # session_id = generateUUID
    cl.user_session.set("session_id" , str(uuid.uuid4()))
    
    # Add step counter to session so that it is saved in thread metadata
    cl.user_session.set("create_step_counter", 0)
    content = "سلام! من دستیار هوش مصنوعی منابع انسانی شرکت هستم. چطور میتونم کمکتون کنم؟"
    msge = cl.Message(content="")
    for token in content:
        await msge.stream_token(token)
    await msge.send()   
    
    
# @cl.on_chat_resume
# async def on_message(message: cl.Message):
#     res = cl.Message(content = "asdfas")
#     await cl.Message(
#         content = f' re: {message.content}'
        
#     ).send()

#----------------------------------
# @cl.on_chat_resume
# async def on_chat_resume():
#     user_id = cl.user_session.get("user_id")
#     session_id = cl.user_session.get("session_id")

#     db = next(get_db())
#     chat_messages = db.query(ChatHistory).filter(
#         ChatHistory.user_id == user_id,
#         ChatHistory.session_id == session_id
#     ).order_by(ChatHistory.timestamp).all()

#     history = []
#     for msg in chat_messages:
#         author = "user" if msg.is_user else "assistant"
#         history.append({
#             "author": author,
#             "content": msg.message,
#             "timestamp": msg.timestamp.isoformat()
#         })

#     # # Load the chat history in the sidebar
#     # await cl.send_chat_history(history)
#         await cl.Message(
#                 content = f' re: {history}'
                
#             ).send()

#----------------------------------


#----------------------------
@cl.on_message
async def main(message: cl.Message):
    # Get current user
    
    user = cl.user_session.get('user')
    
    # await cl.Message(content =f"{user.metadata['user_id']  }").send()
    if user is None:
        await cl.Message(content="Authentication required").send()
        return
    username = user.identifier
    # Get user_id from database
    db = next(get_db())
    user_record = db.query(User).filter(User.username == username).first()
    # await cl.Message(content=f"{user_record}").send()
    if user_record is None:
        await cl.Message(content="User not found in database").send()
        return
    user_id = user_record.id
    # Get or generate session_id
    session_id = cl.user_session.get('session_id')
    if session_id is None:
        session_id = str(uuid.uuid4())
        cl.user_session.set('session_id' , session_id)
    #check if it's a new day, reset daily message count if necessary
    iran_tz = pytz.timezone('Asia/Tehran')
    today = datetime.now(iran_tz).date()
    # await cl.Message(content=f"{today} .........{user_record.last_interaction_data.astimezone(iran_tz).date()}").send()
    if user_record.last_interaction_data.date() != today:
        user_record.daily_message_count = 0
        user_record.last_interaction_data = datetime.now(iran_tz)
        db.commit()

    # #check if the user has exceeded the message limit for the day
    # if user_record.role != "admin":
    #     if user_record.daily_message_count >=10:
    #         await cl.Message(content="تعداد پیام های روزانه بیشتر از حد مجاز شده است. لطفا برای ادامه گفتگو فردا سعی کنید!.").send()  
    #         return  
    # #increment the user's daily message count
    # user_record.daily_message_count += 1
    # user_record.last_interaction_data = datetime.now(iran_tz)
    # db.commit()
    # async with cl.Step(name = "...") as step:
    #     step.input = "hello"
        
    # thinking2_msg = cl.Message(content="در حال پردازش درخواست شما...", disable_feedback=True)
    # await thinking2_msg.send()

    # elements = [cl.Text(content=" ")]
    # thinking_msg = cl.Message(content="", elements=elements)
    # await thinking_msg.send()
    # Now, get the answer
    response = get_answer(message.content, session_id, user_id)

    # await cl.Message(content=response).send()
    # cl.Message(content=response)
    # response = message.content
    # await thinking_msg.remove()
    await step.remove()        
    sections = {}
    for part in response.split('•'):
        if ':' in part:
            key, value = part.split(':', 1)
            sections[key.strip()] = value.strip()

                            # ذخیره‌سازی در متغیرهای جداگانه
    question = sections.get("پرسش", "")
    answer_text = sections.get("پاسخ", "")
    unit = sections.get("واحد", "")
    contact = sections.get("تماس", "")
    elements = []
    if  contact != "-":  
        elements.append(cl.Text(content=f"اطلاعات بیشتر: {contact}", display="inline")) 

    if unit != "-":  
        elements.append(cl.Text(content=f"بخش: {unit}", display="inline"))  
                             
    msg = cl.Message(content="" , elements=elements)
    for token in answer_text:
        await msg.stream_token(token)
    await msg.send()   
                    
               


                  
           
                
    
   
   
    # await cl.Message("Ok!").send()
    # await cl.Message(content=response).send()
    # await cl.sleep(2)
    # await cl.sleep(2)
    # await send_count()
    
    # await send_count()

    await save_thread_history()


    # Send the response to the user
    # await cl.Message(
    #     content=f"{message.content} , {session_id}, {user_id}"
    # ).send()
#--------------------------------------------
#----------------------------------------------------------------
# Helper to convert and load chat history from JSON
# @cl.on_chat_resume
# async def on_chat_resume(thread: ThreadDict):
#     session_id = "test_session_127"  # Use session ID to retrieve the chat history
#     # chat_history_json = historytojson(session_id)  # Retrieve history in JSON format
    
#     # Load the history into the Chainlit session for continued interaction
#     message_history = []
#     for message in message_history:
#         if message["role"] == "user":
#             message_history.append({"role": "user", "content": message["content"]})
#         else:
#             message_history.append({"role": "bot", "content": message["content"]})
    
#     cl.user_session.set("message_history", message_history)  # Set the history in the Chainlit session

#     # Optionally, display the previous messages in the chat UI upon resuming the session
#     for message in message_history:
#         await cl.Message(author=message["role"], content=message["content"]).send()

# # When the user sends a new message
# @cl.on_message
# async def main(message: cl.Message):
#     session_id = "test_session_127"   # Use session ID for history tracking
#     message_history = cl.user_session.get("message_history", [])
#     message_history.append({"role": "user", "content": message.content})
#     cl.user_session.set("message_history", message_history)
    
#     # Call your RAG chain or any response-generating code here
#     await asyncio.gather("chat")

# # Chat start (for new sessions)
# @cl.on_chat_start
# async def start_chat():
#     cl.user_session.set("message_history", [])
#     await cl.Message(content="Chat started.").send()

# @cl.on_chat_start
# async def start3():
#     memory = cl.user_session.get("memory")
#     await cl.Message(content=f"Chat started.{memory}").send()


#----------------------------------------------------
# if __name__ == "__main__":
#     cl.run()




#--------------------------------------------------------------


# @cl.on_chat_start
# async def main():
#     # Add step counter to session so that it is saved in thread metadata
#     cl.user_session.set("create_step_counter", 0)
#     await cl.Message("Hello, send me a message!").send()
#     await send_count()


# @cl.on_message
# async def handle_message():
#     # Wait for queue to be flushed
#     await cl.sleep(2)
#     await send_count()s
#     async with cl.Step(type="tool", name="thinking") as step:
#         step.output = "Thinking..."
#     await cl.Message("Ok!").send()
#     await send_count()

#     await save_thread_history()


# @cl.password_auth_callback
# def auth_callback(username: str, password: str) -> Optional[cl.User]:
#     if (username, password) == ("udmin", "sdmin"):
#         return cl.User(identifier="edmin")
#     else:
#         return None


@cl.on_chat_resume
async def on_chat_resume(thread: ThreadDict):
    user_message_outputs = []  
    assistant_message_outputs = []  

# پردازش thread_history  
    # for thread in thread_history:  
    #     for step in thread['steps']:  
    #         if step['type'] == 'user_message':  
    #             user_message_outputs.append(step['output'])  
    #         elif step['type'] == 'assistant_message':  
    #             assistant_message_outputs.append(step['output'])  
    # await cl.Message(f"Welcome back to {user_message_outputs}").send()
    # paired_outputs = zip(user_message_outputs, assistant_message_outputs)  

    # for index, (user_msg, assistant_msg) in enumerate(paired_outputs, start=1):  
    #    await cl.Message(f"(user_message[{index}] {user_msg}").send()   
    #    await cl.Message(f"assistant_message[{index}] {assistant_msg})").send() 
    # if "metadata" in thread:
    #     await cl.Message(thread["steps"], author="metadata", language="json").send()
    # if "tags" in thread:
    #     await cl.Message(thread["tags"], author="tags", language="json").send()
    #     #----------------------------------------------------------------------------
