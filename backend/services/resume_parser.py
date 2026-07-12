import re
import fitz
import docx
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils.text_cleaner import TextCleaner

class ResumeParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.cleaner   = TextCleaner()

    def extract_text(self):
        ext = self.file_path.rsplit('.', 1)[-1].lower()
        if ext == 'pdf':
            text = ''
            with fitz.open(self.file_path) as doc:
                for page in doc:
                    text += page.get_text('text') + '\n'
        elif ext == 'docx':
            d = docx.Document(self.file_path)
            text = '\n'.join(p.text for p in d.paragraphs if p.text.strip())
        else:
            raise ValueError(f'Unsupported file: {ext}')
        return self.cleaner.clean(text)

    def extract_info(self, text):
        return {
            'name':       self._name(text),
            'email':      self._email(text),
            'phone':      self._phone(text),
            'education':  self._education(text),
            'experience': self._experience(text),
        }

    def _email(self, t):
        m = re.search(r'[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}', t)
        return m.group() if m else ''

    def _phone(self, t):
        m = re.search(r'(\+?\d[\d\s\-().]{7,}\d)', t)
        return m.group().strip() if m else ''

    def _name(self, t):
        for line in t.split('\n'):
            line = line.strip()
            if line and 2 <= len(line.split()) <= 5 and len(line) < 60:
                if '@' not in line and 'http' not in line.lower():
                    return line
        return ''

    def _education(self, t):
        for deg in ['B.E','B.Tech','M.Tech','MBA','MCA','BCA','B.Sc','M.Sc','Ph.D','Bachelor','Master','Diploma']:
            for line in t.split('\n'):
                if deg.lower() in line.lower():
                    return line.strip()
        return ''

    def _experience(self, t):
        m = re.search(r'(\d+\.?\d*)\s*\+?\s*(years?|yrs?)\s*(of\s*)?(experience|exp)', t, re.IGNORECASE)
        if m:
            return m.group().strip()
        count = sum(1 for jt in ['engineer','developer','analyst','manager','intern','consultant'] if jt in t.lower())
        return f'~{count} roles mentioned' if count else 'Not specified'
