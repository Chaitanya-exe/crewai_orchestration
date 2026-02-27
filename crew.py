from crewai import Crew, Process
from agents import financial_analyst, investment_advisor, risk_assessor, verifier
from task import analyze_financial_document, investment_analysis, risk_assessment, verification

def run_crew(query: str, file_path: str="data/sample.pdf"):
    """To run the whole crew"""
    financial_crew = Crew(
        agents=[
            verifier,
            financial_analyst,
            investment_advisor,
            risk_assessor
        ],
        tasks=[
            verification,
            analyze_financial_document,
            investment_analysis,
            risk_assessment
        ],
        process=Process.sequential,
    )
    
    result = financial_crew.kickoff(inputs={
        "query":query,
        "file_path":file_path
    })

    return result