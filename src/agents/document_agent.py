"""
GENESIS Document Agent
Handle documents: PDF reading, text extraction, basic editing
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any, List
from loguru import logger

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False
    logger.warning("PyMuPDF not available - PDF support limited")


class DocumentAgent:
    """
    Document handling agent
    Reads and processes various document formats
    """
    
    def __init__(self):
        logger.info("📄 Document agent initialized")
        
    def read_pdf(self, path: str) -> Optional[str]:
        """
        Extract text from PDF
        
        Args:
            path: Path to PDF file
            
        Returns:
            Extracted text or None
        """
        if not PYMUPDF_AVAILABLE:
            logger.error("PyMuPDF not installed. Run: pip install PyMuPDF")
            return None
            
        try:
            doc = fitz.open(path)
            text = ""
            
            for page_num, page in enumerate(doc):
                text += f"\n--- Page {page_num + 1} ---\n"
                text += page.get_text()
                
            doc.close()
            
            logger.info(f"📄 Read PDF: {Path(path).name} ({len(text)} chars)")
            return text.strip()
            
        except Exception as e:
            logger.error(f"Failed to read PDF: {e}")
            return None
            
    def read_text_file(self, path: str) -> Optional[str]:
        """Read plain text file"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            logger.info(f"📝 Read: {Path(path).name}")
            return content
        except Exception as e:
            logger.error(f"Failed to read file: {e}")
            return None
            
    def read_document(self, path: str) -> Optional[str]:
        """
        Auto-detect and read document
        
        Supports: .txt, .pdf, .md, .json, .csv
        """
        file_path = Path(path)
        suffix = file_path.suffix.lower()
        
        if suffix == ".pdf":
            return self.read_pdf(path)
        elif suffix in [".txt", ".md", ".py", ".js", ".html", ".css", ".json"]:
            return self.read_text_file(path)
        elif suffix == ".csv":
            return self._read_csv(path)
        else:
            # Try as text
            return self.read_text_file(path)
            
    def _read_csv(self, path: str) -> Optional[str]:
        """Read CSV file"""
        try:
            import csv
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                rows = list(reader)
                
            # Format as text
            text = "\n".join([", ".join(row) for row in rows])
            logger.info(f"📊 Read CSV: {Path(path).name} ({len(rows)} rows)")
            return text
            
        except Exception as e:
            logger.error(f"Failed to read CSV: {e}")
            return None
            
    def extract_pdf_pages(
        self, 
        path: str, 
        pages: List[int], 
        output_path: str
    ) -> bool:
        """
        Extract specific pages from PDF
        
        Args:
            path: Source PDF path
            pages: List of page numbers (1-indexed)
            output_path: Output PDF path
            
        Returns:
            True if successful
        """
        if not PYMUPDF_AVAILABLE:
            return False
            
        try:
            doc = fitz.open(path)
            output_doc = fitz.open()
            
            for page_num in pages:
                if 0 < page_num <= len(doc):
                    output_doc.insert_pdf(doc, from_page=page_num-1, to_page=page_num-1)
                    
            output_doc.save(output_path)
            output_doc.close()
            doc.close()
            
            logger.info(f"📄 Extracted {len(pages)} pages to: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to extract pages: {e}")
            return False
            
    def get_document_info(self, path: str) -> Dict[str, Any]:
        """Get document metadata"""
        file_path = Path(path)
        info = {
            "name": file_path.name,
            "path": str(file_path),
            "size": file_path.stat().st_size if file_path.exists() else 0,
            "extension": file_path.suffix,
        }
        
        if file_path.suffix.lower() == ".pdf" and PYMUPDF_AVAILABLE:
            try:
                doc = fitz.open(path)
                info["pages"] = len(doc)
                info["title"] = doc.metadata.get("title", "")
                info["author"] = doc.metadata.get("author", "")
                doc.close()
            except:
                pass
                
        return info
        
    def search_in_document(self, path: str, query: str) -> List[Dict[str, Any]]:
        """
        Search for text in document
        
        Returns:
            List of matches with context
        """
        content = self.read_document(path)
        if not content:
            return []
            
        matches = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            if query.lower() in line.lower():
                matches.append({
                    "line_number": i + 1,
                    "text": line.strip(),
                    "context": lines[max(0, i-1):min(len(lines), i+2)]
                })
                
        logger.info(f"🔍 Found {len(matches)} matches for '{query}'")
        return matches
        
    def summarize_document(
        self, 
        path: str, 
        max_length: int = 500
    ) -> Optional[str]:
        """
        Get a summary of document (first N characters)
        
        For true AI summarization, use the AI Brain
        """
        content = self.read_document(path)
        if not content:
            return None
            
        # Simple extraction-based summary
        summary = content[:max_length]
        if len(content) > max_length:
            # Try to end at sentence
            last_period = summary.rfind('.')
            if last_period > max_length // 2:
                summary = summary[:last_period + 1]
            summary += "..."
            
        return summary
