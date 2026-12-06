import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.db import get_db
from app.models import Chat, Document, Message, User
from app.rag.service import RagService, get_rag_service
from app.schemas import AskIn, ChatCreate, ChatDetail, ChatOut, MessageOut

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chats", tags=["chats"])


def _get_chat(db: Session, chat_id: int, user: User) -> Chat:
    chat = db.get(Chat, chat_id)
    if not chat or chat.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Chat not found")
    return chat


@router.post("", response_model=ChatOut, status_code=status.HTTP_201_CREATED)
def create_chat(
    body: ChatCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    ids = list(dict.fromkeys(body.document_ids))
    docs = db.scalars(
        select(Document).where(Document.id.in_(ids), Document.user_id == user.id)
    ).all()
    if len(docs) != len(ids):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "One or more documents were not found")
    chat = Chat(user_id=user.id, title=body.title or "New chat", documents=list(docs))
    db.add(chat)
    db.commit()
    db.refresh(chat)
    return chat


@router.get("", response_model=list[ChatOut])
def list_chats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(
        select(Chat).where(Chat.user_id == user.id).order_by(Chat.id.desc())
    ).all()


@router.get("/{chat_id}", response_model=ChatDetail)
def get_chat(chat_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _get_chat(db, chat_id, user)


@router.delete("/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chat(chat_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    db.delete(_get_chat(db, chat_id, user))
    db.commit()


@router.post("/{chat_id}/ask", response_model=MessageOut)
def ask(
    chat_id: int,
    body: AskIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    rag: RagService = Depends(get_rag_service),
):
    chat = _get_chat(db, chat_id, user)
    if not chat.documents:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "This chat has no documents attached")

    n = get_settings().max_history_messages
    history = [(m.role, m.content) for m in chat.messages[-n:]]

    # Errors from Gemini/Groq raise ExternalServiceError -> 502 (see main.py).
    standalone = rag.condense_question(body.question, history)
    answer, sources = rag.answer(standalone, [d.id for d in chat.documents])

    if not chat.messages:
        chat.title = body.question[:60]
    db.add(Message(chat_id=chat.id, role="user", content=body.question, sources=[]))
    reply = Message(chat_id=chat.id, role="assistant", content=answer, sources=sources)
    db.add(reply)
    db.commit()
    db.refresh(reply)
    logger.info("chat=%s answered with %d sources", chat.id, len(sources))
    return reply
