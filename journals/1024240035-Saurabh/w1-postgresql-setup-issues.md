# Week 1 : Two Common Problems Setting Up PostgreSQL

I used PostgreSQL (via Docker Compose) as the database for the
ScholarLink backend. Two problems came up while setting it up,
and both are very common.

# Problem 1 : Connection Refused

## Error:

The API could not connect to the database.

> psycopg2.OperationalError: connection to server at
> "localhost" (127.0.0.1), port 5432 failed: Connection
> refused

## Relevant Context

My `.env` file points the app at a database on `localhost`,
which works when I run `uvicorn` directly on my machine:

``` shell
DATABASE_URL=postgresql+psycopg2://scholarlink:scholarlink@localhost:5432/scholarlink
```

but when the API itself runs inside Docker Compose, the same
URL fails.

## Key Observation

There are two separate causes:

1. Inside the `api` container, `localhost` is the container
   itself, not the database container.
2. Even with the right host, the API can start before
   Postgres is ready to accept connections.

## Solution

In `docker-compose.yml`, the `api` service overrides the host
with the service name `db`, and waits for a healthcheck on the
database:

``` yaml
db:
  image: postgres:16-alpine
  healthcheck:
    test: ["CMD-SHELL", "pg_isready -U scholarlink -d scholarlink"]
    interval: 5s
    timeout: 5s
    retries: 10

api:
  environment:
    DATABASE_URL: postgresql+psycopg2://scholarlink:scholarlink@db:5432/scholarlink
  depends_on:
    db:
      condition: service_healthy
```

I also enabled `pool_pre_ping=True` in `create_engine`, so a
connection that died after a database restart is replaced
instead of raising an error.

**Because**

Every container has its own network namespace, so service
names (`db`) are used to reach other containers. And a plain
`depends_on` only waits for the container to *start*, not for
Postgres to be *ready*; `service_healthy` waits for
`pg_isready` to pass.

# Problem 2 : Enum Type Already Exists

## Error:

Running migrations again after a downgrade failed.

> sqlalchemy.exc.ProgrammingError:
> (psycopg2.errors.DuplicateObject) type "user_role"
> already exists

## Relevant Context

My first Alembic migration creates tables with native
PostgreSQL enums (`user_role`, `paper_status`, ...):

``` python
sa.Column(
    "role",
    sa.Enum("STUDENT", "PROFESSOR", "ADMIN", name="user_role"),
    nullable=False,
)
```

The sequence that broke was:

``` shell
alembic upgrade head
alembic downgrade base
alembic upgrade head      # fails here
```

## Key Observation

`op.drop_table(...)` removes the table but not the enum type
that `sa.Enum` created implicitly. After the downgrade the
type `user_role` was still in the database, so the next
`CREATE TYPE` failed.

## Solution

Drop the enum types explicitly at the end of `downgrade()`:

``` python
for enum_name in (
    "notification_event_type",
    "collaboration_request_status",
    "paper_status",
    "user_role",
):
    sa.Enum(name=enum_name).drop(op.get_bind(), checkfirst=True)
```

**Because**

In PostgreSQL an enum is a separate database object, not part
of the table. `checkfirst=True` makes the drop safe to run even
if the type is already gone, so `upgrade` → `downgrade` →
`upgrade` can be repeated any number of times.
