from sqlalchemy import Column, String, Text, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone
import uuid
import os
from dotenv import load_dotenv
load_dotenv()

Base = declarative_base()
url = os.getenv("DATABASE_URL", "")
class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    query = Column(String)
    file_name = Column(String)
    result = Column(Text)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))

engine = create_engine(url)
SessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)