from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from . import models, schemas, crud, processing
from .database import engine, get_db

# Crear tablas en la base de datos
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Chat Message Processing API",
    description="Una API simple para procesar y almacenar mensajes de chat - Evaluación Técnica",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/messages", response_model=schemas.SuccessResponse, status_code=status.HTTP_201_CREATED)
async def create_message(
    message: schemas.MessageCreate,
    db: Session = Depends(get_db)
):
    """
    Endpoint para crear un nuevo mensaje.
    
    - Valida el formato del mensaje
    - Procesa el contenido
    - Almacena en la base de datos
    - Devuelve respuesta en formato especificado
    """
    
    # Verificar si el message_id ya existe
    existing_message = crud.get_message_by_id(db, message.message_id)
    if existing_message:
        error_detail = schemas.ErrorDetail(
            code="DUPLICATE_MESSAGE_ID",
            message="El message_id ya existe",
            details="El ID del mensaje debe ser único"
        )
        error_response = schemas.ErrorResponse(error=error_detail)
        raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=error_response.model_dump()  # ← USA model_dump() en lugar de dict()
        )
    try:
        # Procesar el mensaje
        processed_data = processing.message_processor.process_message(message.model_dump())
        
        # Crear metadata según especificación
        metadata = schemas.MessageMetadata(
            word_count=processed_data['word_count'],
            character_count=processed_data['message_length'],
            processed_at=datetime.now()
        )
        
        # Crear data de respuesta
        response_data = schemas.MessageResponseData(
            message_id=message.message_id,
            session_id=message.session_id,
            content=message.content,
            timestamp=message.timestamp,
            sender=message.sender,
            metadata=metadata
        )
        
        # Guardar en base de datos (para persistencia)
        crud.create_message(db, message, processed_data)
        
        # Devolver respuesta en formato especificado
        return schemas.SuccessResponse(data=response_data)
        
    except Exception as e:
        error_detail = schemas.ErrorDetail(
            code="PROCESSING_ERROR",
            message="Error al procesar el mensaje",
            details=str(e)
        )
        error_response = schemas.ErrorResponse(error=error_detail)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )

@app.get("/api/messages/{session_id}", response_model=List[schemas.MessageResponse])
async def get_messages(
    session_id: str,
    sender: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Endpoint para recuperar mensajes por session_id.
    
    - Permite filtrado por remitente
    - Soporta paginación
    """
    
    if limit > 1000:
        error_detail = schemas.ErrorDetail(
            code="LIMIT_EXCEEDED",
            message="El límite no puede ser mayor a 1000",
            details="Use un límite entre 1 y 1000"
        )
        error_response = schemas.ErrorResponse(error=error_detail)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_response.model_dump()
        )
    
    if sender and sender not in ['user', 'system']:
        error_detail = schemas.ErrorDetail(
            code="INVALID_SENDER",
            message="El sender debe ser 'user' o 'system'",
            details="Los valores válidos para sender son: 'user', 'system'"
        )
        error_response = schemas.ErrorResponse(error=error_detail)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_response.model_dump()
        )
    
    messages = crud.get_messages_by_session(
        db, 
        session_id=session_id, 
        sender=sender,
        limit=limit, 
        offset=offset
    )
    
    if not messages:
        error_detail = schemas.ErrorDetail(
            code="SESSION_NOT_FOUND",
            message="No se encontraron mensajes para esta sesión",
            details=f"No hay mensajes para la sesión: {session_id}"
        )
        error_response = schemas.ErrorResponse(error=error_detail)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error_response.model_dump()
        )
    
    return messages

@app.get("/health")
async def health_check():
    """Endpoint de salud de la API"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Chat Message API"
    }

@app.get("/")
async def root():
    """Endpoint raíz con información de la API"""
    return {
        "message": "Chat Message Processing API - Evaluación Técnica",
        "version": "1.0.0",
        "endpoints": {
            "create_message": "POST /api/messages",
            "get_messages": "GET /api/messages/{session_id}",
            "health_check": "GET /health"
        },
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)