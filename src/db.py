import os, uuid
from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, String, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./silentzero.db")
engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, future=True)
Base = declarative_base()


def utcnow():
    return datetime.now(timezone.utc)


class AuditEvent(Base):
    __tablename__ = "audit_events"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime(timezone=True), default=utcnow)
    actor = Column(String)
    action = Column(String)
    target_identity = Column(String)
    provider = Column(String, default="mock")
    detail = Column(Text)


class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at = Column(DateTime(timezone=True), default=utcnow)
    detection_type = Column(String)
    identity_id = Column(String)
    identity_name = Column(String)
    provider = Column(String)
    status = Column(String, default="open")   # open | investigating | closed
    summary = Column(Text)


# Must be at the bottom — only sees classes defined above this line.
Base.metadata.create_all(engine)
