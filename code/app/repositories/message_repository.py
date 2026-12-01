import uuid

from sqlalchemy import func, select, union_all
from sqlalchemy.orm import Session

from app.models.message import Message
from app.models.user import User


class MessageRepository:
    def __init__(self, db: Session):
        self.db = db

    def contacts(self, user_id: uuid.UUID) -> list[User]:
        exchanges = union_all(
            select(Message.recipient_id.label("contact_id"), Message.created_at)
            .where(Message.sender_id == user_id),
            select(Message.sender_id.label("contact_id"), Message.created_at)
            .where(Message.recipient_id == user_id),
        ).subquery()
        latest = (
            select(exchanges.c.contact_id, func.max(exchanges.c.created_at).label("last_message"))
            .group_by(exchanges.c.contact_id)
            .subquery()
        )
        return list(self.db.scalars(
            select(User).join(latest, User.id == latest.c.contact_id)
            .order_by(latest.c.last_message.desc(), User.id)
        ))

    def history(self, user_id: uuid.UUID, contact_id: uuid.UUID) -> list[Message]:
        return list(self.db.scalars(
            select(Message).where(
                ((Message.sender_id == user_id) & (Message.recipient_id == contact_id))
                | ((Message.sender_id == contact_id) & (Message.recipient_id == user_id))
            ).order_by(Message.created_at, Message.id)
        ))

    def create(self, sender_id: uuid.UUID, recipient_id: uuid.UUID, text: str) -> Message:
        message = Message(sender_id=sender_id, recipient_id=recipient_id, text=text)
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message
