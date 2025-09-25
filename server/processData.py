import re
from typing import List, Union

class PDFTextProcessor:
    """A class to process and clean text extracted from PDF files."""
    
    FIN_KEYWORDS = ["revenue", "profit", "income", "loss", "balance", "equity", "assets", "liabilities", "expenses", "cash"]
    def clean_text(self, text: str) -> str:
        """Clean line breaks, spaces, tabs, and empty lines."""
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"\n\s*\n", "\n", text)
        text = re.sub(r"[ \t]+", " ", text)
        lines = [line.strip() for line in text.split("\n") if line.strip() != ""]
        return "\n".join(lines)
    def extract_keywords(self, text: str) -> str:
        """Return only lines containing financial keywords."""
        lines = text.split("\n")
        key_lines = [line for line in lines if any(k in line.lower() for k in self.FIN_KEYWORDS)]
        return "\n".join(key_lines)
    def chunk_text(self, text: str, chunk_size: int = 2000) -> List[str]:
        """Split text into word chunks for LLM processing."""
        words = text.split()
        chunks = [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
        return chunks