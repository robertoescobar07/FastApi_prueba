from sqlalchemy.orm import Session
from typing import List, Optional
from . import models, schemas

def create_message(db: Session, message: schemas.MessageCreate, processed_data: dict):
    db_message = models.Message(
        message_id=message.message_id,
        session_id=message.session_id,
        content=message.content,
        timestamp=message.timestamp,
        sender=message.sender,
        message_length=processed_data['message_length'],
        word_count=processed_data['word_count'],
        processed_content=processed_data['processed_content']
    )
    
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message

def get_messages_by_session(
    db: Session, 
    session_id: str, 
    sender: Optional[str] = None,
    limit: int = 100, 
    offset: int = 0
) -> List[models.Message]:
    query = db.query(models.Message).filter(models.Message.session_id == session_id)
    
    if sender:
        query = query.filter(models.Message.sender == sender)
    
    return query.offset(offset).limit(limit).all()

def get_message_by_id(db: Session, message_id: str) -> Optional[models.Message]:
    return db.query(models.Message).filter(models.Message.message_id == message_id).first()

def get_message_count_by_session(db: Session, session_id: str) -> int:
    return db.query(models.Message).filter(models.Message.session_id == session_id).count()