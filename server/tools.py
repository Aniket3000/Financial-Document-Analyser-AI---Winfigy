## Importing libraries and files
import os
from dotenv import load_dotenv
from crewai_tools import tools
from crewai_tools import SerperDevTool
from typing import Type
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from pypdf import PdfReader
import re
from typing import List, Union
from processData import PDFTextProcessor
from pydantic import PrivateAttr
import logging

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__.upper())


## Creating search tool
search_tool = SerperDevTool()

## Creating Verification Assessment Tool
class IntentVerificationToolInput(BaseModel):
    """Input schema for IntentVerificationToolInput."""
    path: str = Field(..., description="Path of the pdf file.")

class IntentVerificationTool(BaseTool):
    name: str = "IntentVerificationTool"
    description: str = "Verifies if the document is financial related or not."
    args_schema: Type[BaseModel] = IntentVerificationToolInput
    _processor: PDFTextProcessor = PrivateAttr(default_factory=PDFTextProcessor)
    
    def _run(self, path: str, chunk_size: int = 2000, max_chars: int = 5000) -> Union[str, List[str]]:
        
        logger.info(f"Reading file from path: {path}")
        full_report = ""
        # Assuming currently in pdf format can add more formats later
        try:
            reader = PdfReader(path)
            for page in reader.pages:
                content = page.extract_text() or ""
                # Clean up formatting quirks
                while "\n\n" in content:
                    content = content.replace("\n\n", "\n")
                full_report += content + "\n"
        except Exception as e:
            return f"Error reading PDF: {str(e)}"
        
        if full_report == "":
            return "No text found in the PDF/Error reading pdf."
        file_content = full_report        
        cleaned_text = self._processor.clean_text(file_content)
        extracted_text = self._processor.extract_keywords(cleaned_text)
        final_text = extracted_text if extracted_text else cleaned_text

        # Truncate large docs
        if len(final_text) <= max_chars:
            return final_text

        # Chunk large docs
        return self._processor.chunk_text(final_text, chunk_size)

        

## Creating custom pdf reader tool
class FinancialDocumentToolInput(BaseModel):
    """Input schema for FinancialDocumentToolInput."""
    file_content: Union[str, List[str]] = Field(..., description="Financial data as text.")

class FinancialDocumentTool(BaseTool):
    name: str = "FinancialDocumentTool"
    description: str = "Reads financial PDF and returns full text."
    args_schema: Type[BaseModel] = FinancialDocumentToolInput
    
    def _run(self, file_content: Union[str, List[str]]) -> str:
        if isinstance(file_content, list):
        # maybe concatenate or summarize chunks
            return "\n".join(file_content)
        return file_content


## Creating Investment Analysis Tool
class InvestmentToolInput(BaseModel):
    """Input schema for InvestmentToolInput."""
    file_content: Union[str, List[str]] = Field(..., description="Financial data as text.")
    
class InvestmentTool(BaseTool):
    name: str = "InvestmentTool"
    description: str = "Analyzes financial document and provides investment recommendations."
    args_schema: Type[BaseModel] = InvestmentToolInput
    
    def _run(self, file_content: Union[str, List[str]]) -> str:
        if isinstance(file_content, list):
        # maybe concatenate or summarize chunks
            return "\n".join(file_content)
        return file_content


## Creating Risk Assessment Tool
class RiskToolInput(BaseModel):
    """Input schema for InvestmentToolInput."""
    file_content: Union[str, List[str]] = Field(..., description="Financial data as text.")
    
class RiskTool(BaseTool):
    name: str = "RiskTool"
    description: str = "Analyzes financial document and provides risk assessment."
    args_schema: Type[BaseModel] = RiskToolInput

    def _run(self, file_content: Union[str, List[str]]) -> str:
        if isinstance(file_content, list):
        # maybe concatenate or summarize chunks
            return "\n".join(file_content)
        return file_content

