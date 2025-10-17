from sqlalchemy import Column, String, DateTime, Integer
from .database import Base

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(String, unique=True, index=True, nullable=False)
    session_id = Column(String, index=True, nullable=False)
    content = Column(String, nullable=False)
    timestamp = Column(DateTime, nullable=False)
    sender = Column(String, nullable=False)
    message_length = Column(Integer)
    word_count = Column(Integer)
    processed_content = Column(String)

    def __repr__(self):
        return f"<Message {self.message_id} - {self.sender}>"