# Week 4 : Messaging Backend

# Goal

Let researchers send direct messages to each other, so that
people who find a paper can contact its authors.

## Relevant Context

Messaging was added after the first migration, as its own
Alembic revision (`7ed03b94c121_add_messages`) on top of the
initial schema.

``` python
class Message(Base):
    __tablename__ = "messages"
    id: Mapped[uuid.UUID]
    sender_id: Mapped[uuid.UUID]      # FK users.id, ON DELETE CASCADE
    recipient_id: Mapped[uuid.UUID]   # FK users.id, ON DELETE CASCADE
    text: Mapped[str]                 # max 2000 characters
    created_at: Mapped[datetime]      # server default now()
```

## Endpoints

| Method | Route                  | Purpose                              |
| ------ | ---------------------- | ------------------------------------ |
| GET    | `/messages`            | People I have exchanged messages with |
| GET    | `/messages/{id}`       | Full conversation with one person    |
| POST   | `/messages/{id}`       | Send a message                       |

All three require a valid JWT through `get_current_user`.

## What I Built

- **Contact list.** `MessageRepository.contacts()` combines
  messages I sent and received with `UNION ALL`, groups by the
  other person and orders by the most recent message, so the
  latest conversation comes first.
- **Conversation history.** One query returns messages in both
  directions between two users, ordered by time (and by id to
  keep the order stable).
- **Validation.** Text is trimmed and must be 1 to 2000
  characters. Messaging yourself returns `400`; messaging a
  missing or deactivated user returns `404`.
- **Indexes.** Two composite indexes, `(sender_id, recipient_id,
  created_at)` and `(recipient_id, sender_id, created_at)`,
  so each direction of a conversation can be read quickly.

## Key Observation

A conversation is the same set of rows whichever side asks for
it, so the history query has to match both directions
(`A→B` or `B→A`). That is why there are two indexes instead of
one.

**Because**

A single index on `(sender_id, recipient_id)` helps only one
direction; the second index covers the reverse lookup. Using
`ON DELETE CASCADE` also means that removing a user does not
leave orphaned messages behind.
