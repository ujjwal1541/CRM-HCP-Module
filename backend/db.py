"""SQLAlchemy models — works with SQLite / MySQL / Postgres."""
import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hcp_crm.db")
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class HCP(Base):
    __tablename__ = "hcps"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    specialty = Column(String(120))
    institution = Column(String(200))


class Interaction(Base):
    __tablename__ = "interactions"
    id = Column(Integer, primary_key=True)
    hcp_name = Column(String(200))
    interaction_date = Column(String(40))
    interaction_type = Column(String(60))
    sentiment = Column(String(40))
    materials_shared = Column(Text)
    discussion_topic = Column(Text)
    notes = Column(Text)
    followup_action = Column(Text)
    followup_date = Column(String(40))
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)
    # seed a few HCPs so search_hcp is useful
    db = SessionLocal()
    try:
        if db.query(HCP).count() == 0:
            db.add_all([
                HCP(name="Dr. Sarah Chen", specialty="Cardiology", institution="Mount Sinai"),
                HCP(name="Dr. Michael Rodriguez", specialty="Oncology", institution="Cleveland Clinic"),
                HCP(name="Dr. Emily Patel", specialty="Neurology", institution="Johns Hopkins"),
                HCP(name="Dr. James Kim", specialty="Endocrinology", institution="Mayo Clinic"),
                HCP(name="Dr. Aisha Okonkwo", specialty="Pediatrics", institution="Boston Children's"),
            ])
            db.commit()
    finally:
        db.close()
