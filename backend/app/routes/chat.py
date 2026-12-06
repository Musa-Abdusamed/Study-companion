
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.dependencies import get_current_user
from backend.app.models.chat import Chat, ChatMessage
from backend.app.models.user import User
from backend.app.rag.engine import ask_question


router = APIRouter(prefix="/chat", tags=["Chat"])


# -------------------------
# Request schemas
# -------------------------

class ChatCreateRequest(BaseModel):
    title: str = Field(default="New Chat", min_length=1, max_length=200)


class MessageRequest(BaseModel):
    content: str = Field(min_length=2, max_length=2000)


# -------------------------
# Helper: verify ownership
# -------------------------

def get_owned_chat(
    chat_id: int,
    user_id: int,
    db: Session
):
    chat = db.query(Chat).filter(
        Chat.id == chat_id,
        Chat.user_id == user_id
    ).first()

    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )

    return chat


# -------------------------
# Create a new chat
# POST /api/chat/
# -------------------------

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_chat(
    request: ChatCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chat = Chat(
        user_id=current_user.id,
        title=request.title.strip() or "New Chat"
    )

    db.add(chat)
    db.commit()
    db.refresh(chat)

    return {
        "id": chat.id,
        "title": chat.title,
        "created_at": chat.created_at
    }


# -------------------------
# List the current user's chats
# GET /api/chat/
# -------------------------

@router.get("/")
def list_chats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chats = db.query(Chat).filter(
        Chat.user_id == current_user.id
    ).order_by(Chat.updated_at.desc()).all()

    return [
        {
            "id": chat.id,
            "title": chat.title,
            "created_at": chat.created_at,
            "updated_at": chat.updated_at
        }
        for chat in chats
    ]


# -------------------------
# Retrieve a chat and its messages
# GET /api/chat/{chat_id}
# -------------------------

@router.get("/{chat_id}")
def get_chat(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chat = get_owned_chat(chat_id, current_user.id, db)

    messages = db.query(ChatMessage).filter(
        ChatMessage.chat_id == chat.id
    ).order_by(ChatMessage.created_at.asc(), ChatMessage.id.asc()).all()

    return {
        "id": chat.id,
        "title": chat.title,
        "created_at": chat.created_at,
        "messages": [
            {
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "sources": message.sources or [],
                "created_at": message.created_at
            }
            for message in messages
        ]
    }


# -------------------------
# Send a message
# POST /api/chat/{chat_id}/messages
# -------------------------

@router.post("/{chat_id}/messages")
def send_message(
    chat_id: int,
    request: MessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chat = get_owned_chat(chat_id, current_user.id, db)

    question = request.content.strip()

    if len(question) < 2:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Question must contain at least 2 characters"
        )

    try:
        # Save the student's question first.
        user_message = ChatMessage(
            chat_id=chat.id,
            role="user",
            content=question,
            sources=[]
        )

        db.add(user_message)
        db.commit()
        db.refresh(user_message)

        # Generate an answer using all uploaded study materials.
        result = ask_question(question=question)

        answer = result.get("answer", "I could not generate an answer.")
        sources = result.get("sources", [])

        assistant_message = ChatMessage(
            chat_id=chat.id,
            role="assistant",
            content=answer,
            sources=sources
        )

        db.add(assistant_message)

        # Use the first question as the chat title.
        if chat.title == "New Chat":
            chat.title = question[:60]

        chat.updated_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(assistant_message)

        return {
            "question": {
                "id": user_message.id,
                "role": user_message.role,
                "content": user_message.content,
                "created_at": user_message.created_at
            },
            "answer": {
                "id": assistant_message.id,
                "role": assistant_message.role,
                "content": assistant_message.content,
                "sources": assistant_message.sources or [],
                "created_at": assistant_message.created_at
            }
        }

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not process your message: {str(error)}"
        )


# -------------------------
# Delete a chat
# DELETE /api/chat/{chat_id}
# -------------------------

@router.delete("/{chat_id}")
def delete_chat(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chat = get_owned_chat(chat_id, current_user.id, db)

    db.delete(chat)
    db.commit()

    return {
        "message": "Chat deleted successfully",
        "chat_id": chat_id
    }
