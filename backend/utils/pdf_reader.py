"""
utils/pdf_reader.py — Extract raw text from PDF using pdfminer.six
(Compatible with Windows Application Control policies)
"""
import io
from pdfminer.high_level import extract_text, extract_pages
from pdfminer.layout import LTTextContainer


class PDFReader:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def extract(self) -> str:
        """Extract all text from PDF."""
        try:
            text = extract_text(self.file_path)
            return text or ''
        except Exception as e:
            raise RuntimeError(f"Failed to read PDF '{self.file_path}': {e}")

    def extract_by_page(self) -> list:
        """Return text split by page."""
        pages = []
        try:
            for page_num, page_layout in enumerate(extract_pages(self.file_path), start=1):
                page_text = ''
                for element in page_layout:
                    if isinstance(element, LTTextContainer):
                        page_text += element.get_text()
                pages.append({'page': page_num, 'text': page_text})
        except Exception as e:
            raise RuntimeError(f"Failed to read PDF pages: {e}")
        return pages

    def get_metadata(self) -> dict:
        """Return basic file metadata."""
        import os
        stat = os.stat(self.file_path)
        return {
            'file_path': self.file_path,
            'file_size': stat.st_size,
        }
