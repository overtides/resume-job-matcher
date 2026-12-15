# ResumeProcessor: Loads and parses resume data

from .resume_loader import ResumeLoader
from .resume_parser import ResumeParser

class ResumeProcessor:
    def __init__(self):
        self.loader = ResumeLoader()
        self.parser = ResumeParser()

    def process_resume(self, filepath:str):
        text = self.loader.load(filepath)
        if not text:
            print(f"Failed to load resume from {filepath}")
            return None
        
        parsed_data = self.parser.extract_sections(text)
        return parsed_data
