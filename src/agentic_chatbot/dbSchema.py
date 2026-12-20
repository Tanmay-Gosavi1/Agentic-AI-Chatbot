from datetime import datetime
from pathlib import Path
from typing import final
from sqlalchemy import create_engine , Column , Integer , String , Text , DateTime
from sqlalchemy.orm import declarative_base , sessionmaker

Path('data').mkdir(exist_ok=True)

DATABASE_URL = "sqlite:///data/chatbot_memory.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine, autoflush=False , autocommit=False)
Base = declarative_base()

class Conversation(Base) :
    __tablename__ = "conversations"

    id = Column(Integer , primary_key=True , index=True)
    thread_id= Column(String , unique=True , index=True)
    title= Column(String , default="New chat")
    created_at = Column(DateTime , default=datetime.now())
    updated_at = Column(DateTime , default=datetime.now())

class ChatMessage(Base) :
    __tablename__ = "chat_messages"

    id = Column(Integer , primary_key=True , index=True)
    thread_id= Column(String , index=True)
    role = Column(String)
    content = Column(Text)
    created_at = Column(DateTime , default=datetime.now())

class LongTermMemory(Base) :
    __tablename__ = "long_term_memory"

    id = Column(Integer , primary_key=True , index=True)
    thread_id = Column(String, index=True)
    memory = Column(Text)
    created_at = Column(DateTime , default=datetime.now())

def init_db() :
    Base.metadata.create_all(bind=engine)

def create_and_update_conversation(thread_id : str , first_message : str | None = None) :
    db = SessionLocal()

    try : 
        convo = (
            db.query(Conversation)
            .filter(Conversation.thread_id == thread_id)
            .first()
        )

        if not convo :
            title = "New Chat"

            if first_message : 
                title = first_message.strip()[:40]
                if len(first_message.strip()) > 40 :
                    title += "..."

            convo = Conversation(
                thread_id = thread_id,
                title = title ,
                created_at = datetime.now() , 
                updated_at = datetime.now() 
            ) 

            db.add(convo)

        else :
            convo.updated_at = datetime.now()

        db.commit()

    finally :
        db.close()

def list_conversations() : 
    db = SessionLocal()

    try : 
        return (
            db.query(Conversation)
            .filter(Conversation.updated_at.desc())
            .all()
        )
    finally :
        db.close()

def save_chat_message(thread_id : str , role: str , content : str):
    db = SessionLocal()

    try : 
        msg = ChatMessage(
            thread_id = thread_id, 
            role = role ,
            content = content , 
            created_at = datetime.now()
        )

        db.add(msg)

        convo = db.query(Conversation).filter(Conversation.thread_id == thread_id).first()

        if convo : 
            convo.updated_at = datetime.now()

        db.commit()

    finally :
        db.close()


def get_chat_history(thread_id : str) -> str:
    db = SessionLocal()
    try : 
        return (
            db.query(Conversation)
            .filter(Conversation.thread_id == thread_id)
            .order_by(Conversation.created_at.asc())
            .all()
        )
    finally :
        db.close()

def save_memory(thread_id :str , memory: str) -> None:
    db = SessionLocal()
    try :
        long_memory = LongTermMemory(
            thread_id = thread_id ,
            memory = memory, 
            created_at= datetime.now()
        ) 

        db.add(long_memory)
        db.commit()

    finally : 
        db.close() 

def search_memory(thread_id : str) -> str:
    db = SessionLocal()
    try:
        memories =  (
            db.query(LongTermMemory)
            .filter(LongTermMemory.thread_id == thread_id)
            .order_by(LongTermMemory.created_at.desc())
            .limit(20)
            .all()
        )

        if not memories : 
            return "No saved memory found!"

        return "\n".join(f"{m.memory}" for m in memories)
    
    finally :
        db.close()