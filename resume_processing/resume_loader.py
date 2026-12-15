# ResumeLoader: Loads resume text

import os
from typing import Optional

class ResumeLoader:
    def load(self, filepath: str) -> Optional[str]:
        if not os.path.exists(filepath):
            print(f"File cannot be found @ {filepath}")
            return None

        readers = {
            ".txt": self._read_txt,
            ".pdf": self._read_pdf,
            ".docx": self._read_docx,
        }

        extension = os.path.splitext(filepath)[1].lower()
        reader = readers.get(extension)

        if reader is None:
            print("Sorry, that is an unsupported file type. Accepted types: .txt, .pdf, .docx")
            return None

        try:
            return reader(filepath)
        except Exception as error:
            print(f"Error reading file at {filepath}: {error}")
            return None

    def _read_txt(self, filepath: str) -> str:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()

    def _read_pdf(self, filepath: str) -> str:
        from pypdf import PdfReader

        reader = PdfReader(filepath)
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
        return "\n".join(pages)

    def _read_docx(self, filepath: str) -> str:
        from docx import Document

        document = Document(filepath)
        lines = []
        for paragraph in document.paragraphs:
            lines.append(paragraph.text)
        return "\n".join(lines)