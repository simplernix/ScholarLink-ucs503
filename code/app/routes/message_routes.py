import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.repositories.message_repository import MessageRepository
from app.repositories.user_repository import UserRepository
from app.schemas.paper import UserSummary

router = APIRouter(prefix="/messages", tags=["messages"])


class MessageInput(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    sender_id: uuid.UUID
    recipient_id: uuid.UUID
    text: str
    created_at: datetime


@router.get("", response_model=list[UserSummary])
def list_contacts(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return MessageRepository(db).contacts(user.id)


@router.get("/{contact_id}", response_model=list[MessageOut])
def read_conversation(
    contact_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return MessageRepository(db).history(user.id, contact_id)


@router.post("/{contact_id}", response_model=MessageOut, status_code=201)
def send_message(
    contact_id: uuid.UUID,
    payload: MessageInput,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if contact_id == user.id:
        raise HTTPException(status_code=400, detail="Choose another user to message.")
    recipient = UserRepository(db).get_by_id(contact_id)
    if recipient is None or not recipient.is_active:
        raise HTTPException(status_code=404, detail="This user is unavailable.")
    return MessageRepository(db).create(user.id, contact_id, payload.text)
