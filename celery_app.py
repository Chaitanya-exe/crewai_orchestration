from celery import Celery
from crew import run_crew
import os
from test import crew
from database import AnalysisResult, SessionLocal
import time

celery = Celery(
    "financial_tasks_worker",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0"
)

@celery.task(bind=True)
def analyse_financial_task(self, query: str, file_path: str):
    result = None
    try:
        # result = crew.kickoff()

        result = run_crew(query, file_path)

        db = SessionLocal()
        record = AnalysisResult(
            query=query,
            file_name=file_path,
            result=str(result)
        )
        db.add(record)
        db.commit()

        return record.id
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise self.retry(exc=e, countdown=5, max_retries=2)
    # finally:
    #     # Clean up uploaded file
    #     if os.path.exists(file_path):
    #         try:
    #             os.remove(file_path)
    #         except:
    #             pass 