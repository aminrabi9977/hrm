from sqlalchemy import Column, Integer, String, create_engine, Boolean, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

# SQLite database URL
DATABASE_URL = "sqlite:///./users.db"
print(f"connecting to database at {DATABASE_URL}")

# Create the engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Base class for declarative models
Base = declarative_base()

# Session local class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# User model
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True)
    deactivated_at = Column(DateTime, nullable=True)
    role = Column(String(10), default="user")

    chat_histories = relationship("ChatHistory", back_populates="user")

    daily_message_count = Column(Integer, default=0)
    last_interaction_data = Column(DateTime, default=datetime.utcnow)


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    session_id = Column(String(100), index=True)
    message = Column(String, nullable=False)
    is_user = Column(Boolean, default=True)  # True if the message is from the user, False if from the assistant
    timestamp = Column(DateTime(timezone=True))

    user = relationship("User", back_populates="chat_histories")

# Create the database tables
Base.metadata.create_all(bind=engine)