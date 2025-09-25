import os
from crewai import Crew, Process
from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from task import analyze_financial_document, investment_analysis, risk_assessment, verification
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__.upper())

def run_crew(query: str, file_path: str="data/sample.pdf"):
    """To run the whole crew"""
    financial_crew = Crew(
        agents=[verifier, financial_analyst, investment_advisor, risk_assessor],
        tasks=[verification, analyze_financial_document, investment_analysis, risk_assessment],
        process=Process.sequential,
        verbose=True,
        output_log_file="crew_execution.json" # Logs will be in JSON format
    )
    result = None
    all_tasks_output = []
    try:
        crew_result = financial_crew.kickoff({'query': query, 'path': file_path})
        if hasattr(crew_result, 'tasks_output') and crew_result.tasks_output:
            final_task_output = crew_result.tasks_output[-1]
            return final_task_output.raw
        else:
            return "No output from crew."

    except Exception as e:
        logger.error(f"Error running crew: {str(e)}")

    return all_tasks_output[-1].raw if all_tasks_output else "No output from crew."

async def run_analysis_and_clean(file_path: str, query: str) -> str:
    """Helper function to run the crew and ensure cleanup."""
    try:
        analysis_result = run_crew(query=query, file_path=file_path)
        return analysis_result
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

def create_pdf_from_string(analysis_report: str) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                            rightMargin=72, leftMargin=72,
                            topMargin=72, bottomMargin=18)
    styles = getSampleStyleSheet()

    flowables = [
        Paragraph("Investment Analysis Report", styles['Heading1']),
        Spacer(1, 12),
        Paragraph(analysis_report.replace("\n", "<br/>"), styles['Normal']),
    ]
    doc.build(flowables)
    buffer.seek(0)
    return buffer