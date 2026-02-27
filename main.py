from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import os
import uuid
import asyncio
from database import AnalysisResult, SessionLocal
from crewai import Crew, Process
from celery_app import celery, analyse_financial_task
from celery.result import AsyncResult
from agents import financial_analyst, investment_advisor, risk_assessor, verifier
from task import analyze_financial_document, investment_analysis, risk_assessment, verification

app = FastAPI(title="Financial Document Analyzer")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running"}

@app.post("/analyze")
async def analyze(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights")
):
    """Analyze financial document and provide comprehensive investment recommendations"""
    
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"
    
    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Save uploaded file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Validate query
        if query=="" or query is None:
            query = "Analyze this financial document for investment insights"
            
        # Process the financial document with all analysts
        task = analyse_financial_task.delay(query, file_path)

        return {
            "status":"processing",
            "id": str(task.id)
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing financial document: {str(e)}")


@app.get("/status/{task_id}")
def get_status(task_id: str):
    try:
        task_result = AsyncResult(task_id, app=celery)

        if task_result.state == "PENDING":
            return {"status": "processing"}
        elif task_result.state == "SUCCESS":
            return {
                "status": "completed",
                "result": task_result.result
            }
        else:
            return {
                "status": task_result.state,
                "error": str(task_result.info)
            }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error checking the status: {str(e)}")


@app.get("/result/{analysis_id}")
def get_result(analysis_id: str):
    try:
        db = SessionLocal()
        record = db.query(AnalysisResult).filter_by(id=analysis_id).first()
        db.close()

        if not record:
            return {"error": "Not found"}

        return {
            "query": record.query,
            "result": record.result,
            "created_at": record.created_at
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error fetching the results: {str(e)}")
    finally:
        # Clean up uploaded file
        if os.path.exists(record.file_name):
            try:
                os.remove(record.file_name)
            except:
                pass 



if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)