# from database import Base, engine
from database2 import Base, engine
# from alembic import context  
# Create all tables
Base.metadata.create_all(bind=engine)