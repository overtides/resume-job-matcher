# TestResumeLoader: Unit tests for loading resumes from .txt and .docx files
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tempfile
import unittest
from docx import Document
from reportlab.pdfgen import canvas
from resume_processing.resume_loader import ResumeLoader

class TestResumeLoader(unittest.TestCase):
    def setUp(self):
        self.loader = ResumeLoader()
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def make_path(self, filename):
        return os.path.join(self.temp_dir.name, filename)

    # - - - - - - - - - supported file formats - - - - - - - - - #
    def test_loads_txt_file(self):
        path = self.make_path("resume.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write("EDUCATION\nBS Computer Science")

        self.assertEqual(self.loader.load(path), "EDUCATION\nBS Computer Science")

    def test_loads_docx_file(self):
        path = self.make_path("resume.docx")
        document = Document()
        document.add_paragraph("EDUCATION")
        document.add_paragraph("BS Computer Science")
        document.save(path)

        text = self.loader.load(path)
        self.assertIn("EDUCATION", text)
        self.assertIn("BS Computer Science", text)

    def test_loads_pdf_file(self):
        path = self.make_path("resume.pdf")
        pdf = canvas.Canvas(path)
        pdf.drawString(72, 720, "EDUCATION")
        pdf.drawString(72, 700, "BS Computer Science")
        pdf.save()

        text = self.loader.load(path)
        self.assertIn("EDUCATION", text)
        self.assertIn("BS Computer Science", text)

    # - - - - - - - - - file extension handling - - - - - - - - - #
    def test_file_extension_is_case_insensitive(self):
        path = self.make_path("resume.TXT")
        with open(path, "w", encoding="utf-8") as f:
            f.write("hello")

        self.assertEqual(self.loader.load(path), "hello")

    # - - - - - - - - - file & input error handling - - - - - - - - - #
    def test_missing_file_returns_none(self):
        self.assertIsNone(self.loader.load(self.make_path("nope.txt")))

    def test_unsupported_file_type_returns_none(self):
        path = self.make_path("resume.rtf")
        with open(path, "w", encoding="utf-8") as f:
            f.write("hello")

        self.assertIsNone(self.loader.load(path))

    # - - - - - - - - - corrupt file handling - - - - - - - - - #
    def test_corrupt_pdf_returns_none(self):
        path = self.make_path("resume.pdf")
        with open(path, "w", encoding="utf-8") as f:
            f.write("this is not a real pdf")

        self.assertIsNone(self.loader.load(path))

if __name__ == "__main__":
    unittest.main()