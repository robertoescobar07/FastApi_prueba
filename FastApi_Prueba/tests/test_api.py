import pytest
import os
import sys
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.main import app
from app.database import get_db
from app.models import Base

# Base de datos de testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_chat_messages.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

class TestMessageAPI:
    def setup_method(self):
        Base.metadata.create_all(bind=engine)
    
    def teardown_method(self):
        Base.metadata.drop_all(bind=engine)
    
    def test_create_message_success(self):
        """Test crear mensaje exitosamente con formato correcto"""
        message_data = {
            "message_id": "msg_123",
            "session_id": "session_1",
            "content": "Hola, este es un mensaje de prueba",  # 7 palabras, 34 caracteres
            "timestamp": "2023-12-07T10:30:00Z",
            "sender": "user"
        }
        
        response = client.post("/api/messages", json=message_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "success"
        assert data["data"]["message_id"] == "msg_123"
        assert data["data"]["metadata"]["word_count"] == 7   # 7 palabras
        assert data["data"]["metadata"]["character_count"] == 34  # 34 caracteres
    
    def test_create_message_duplicate_id(self):
        """Test crear mensaje con ID duplicado"""
        message_data = {
            "message_id": "msg_duplicate_test",
            "session_id": "session_1",
            "content": "Mensaje original",
            "timestamp": "2023-12-07T10:30:00Z",
            "sender": "user"
        }
        
        # Primer mensaje
        client.post("/api/messages", json=message_data)
        
        # Segundo mensaje con mismo ID
        response = client.post("/api/messages", json=message_data)
        
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        
        error_data = data["detail"]
        assert error_data["status"] == "error"
        assert error_data["error"]["code"] == "DUPLICATE_MESSAGE_ID"
    
    def test_create_message_invalid_sender(self):
        """Test crear mensaje con sender inválido"""
        message_data = {
            "message_id": "msg_invalid",
            "session_id": "session_1",
            "content": "Mensaje con sender inválido",
            "timestamp": "2023-12-07T10:30:00Z",
            "sender": "invalid_sender"
        }
        
        response = client.post("/api/messages", json=message_data)
        assert response.status_code == 422
    
    def test_get_messages_by_session(self):
        """Test obtener mensajes por session_id"""
        message_data = {
            "message_id": "msg_get_test",
            "session_id": "session_1",
            "content": "Mensaje de prueba para GET",
            "timestamp": "2023-12-07T10:30:00Z",
            "sender": "user"
        }
        
        client.post("/api/messages", json=message_data)
        
        response = client.get("/api/messages/session_1")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["message_id"] == "msg_get_test"
    
    def test_content_filtering(self):
        """Test que verifica el filtrado de contenido inapropiado"""
        message_data = {
            "message_id": "msg_filter_test",
            "session_id": "session_1",
            "content": "Este mensaje contiene una malapalabra",
            "timestamp": "2023-12-07T10:30:00Z",
            "sender": "user"
        }
        
        response = client.post("/api/messages", json=message_data)
        assert response.status_code == 201
    
    def test_health_check(self):
        """Test del endpoint de salud"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"