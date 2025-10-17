from pydantic import BaseModel, validator
from datetime import datetime
from typing import Optional, Dict, Any
import re

class MessageBase(BaseModel):
    message_id: str
    session_id: str
    content: str
    timestamp: datetime
    sender: str
    
    @validator('sender')
    def validate_sender(cls, v):
        if v not in ['user', 'system']:
            raise ValueError('Sender must be either "user" or "system"')
        return v
    
    @validator('message_id')
    def validate_message_id(cls, v):
        if not re.match(r'^[a-zA-Z0-9_-]+$', v):
            raise ValueError('Message ID must contain only alphanumeric characters, underscores, and hyphens')
        return v

class MessageCreate(MessageBase):
    pass

# Esquemas para la respuesta según el PDF
class MessageMetadata(BaseModel):
    word_count: int
    character_count: int
    processed_at: datetime

class MessageResponseData(BaseModel):
    message_id: str
    session_id: str
    content: str
    timestamp: datetime
    sender: str
    metadata: MessageMetadata

class SuccessResponse(BaseModel):
    status: str = "success"
    data: MessageResponseData

class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[str] = None

class ErrorResponse(BaseModel):
    status: str = "error"
    error: ErrorDetail

# Esquemas para GET (mantener compatibilidad)
class MessageResponse(MessageBase):
    id: int
    message_length: int
    word_count: int
    processed_content: str
    
    class Config:
        from_attributes = True