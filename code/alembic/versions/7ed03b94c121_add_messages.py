"""Add direct messages."""

from alembic import op
import sqlalchemy as sa


revision = "7ed03b94c121"
down_revision = "4fd2798321d2"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "messages",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("sender_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("recipient_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("text", sa.String(2000), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index(
        "ix_messages_sender_recipient_created", "messages", ["sender_id", "recipient_id", "created_at"]
    )
    op.create_index(
        "ix_messages_recipient_sender_created", "messages", ["recipient_id", "sender_id", "created_at"]
    )


def downgrade():
    op.drop_table("messages")
