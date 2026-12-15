# ResumeParser: Normalizes resume text & extracts sections

import re

class ResumeParser:

    LIST_OF_SKILLS = [
        "Python", "C++", "C#", "Java", "SQL", "Javascript", "PHP", "HTML", "CSS",
        "Android", "iOS", "Windows", "macOS", "Linux", "MySQL", "AWS", "Azure",
        "Google Cloud", "Docker", "Git", "Github", "PowerShell", "TCP/IP", "HTTP", "HTTPS"
    ]

    def normalize_text(self, text:str) -> str:
        text = re.sub(r'\r\n|\r', '\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n+', '\n', text)
        return text.strip()

    def section_extractor(self, text:str, start_headers, end_headers):
        all_lines = text.splitlines()
        lines = []

        for line in all_lines:
            cleaned_line = line.strip()
            if cleaned_line != "":
                lines.append(cleaned_line)

        target = False
        section_lines = []

        for line in lines:
            found = False
            for header in start_headers:
                if header.upper() in line.upper():
                    found = True
                    break
            
            if found:
                target = True
                continue

            if target:
                end_section = False
                for header in end_headers:
                    if header.upper() in line.upper():
                        end_section = True
                        break
                if end_section:
                    break

            if target:
                section_lines.append(line)

        if section_lines:
            return section_lines
        else:
            return ["N/A"]

    def extract_skills(self, text:str):
        skills_found = []
        for skill in self.LIST_OF_SKILLS:
            if skill.lower() in text.lower():
                skills_found.append(skill)
        return skills_found

    def extract_sections(self, text:str):
        text = self.normalize_text(text)

        education_start = ["education"]
        skills_start = ["skills", "technical skills"]
        stop_headers = ["education", "skills", "technical skills", "project", "projects"]

        edu_lines = self.section_extractor(text, education_start, stop_headers)

        if edu_lines != ["N/A"]:
            edu_text = "\n".join(edu_lines)

        else:
            edu_text = "N/A"
        
        edu_data = {"education": edu_text}

        skills_lines = self.section_extractor(text, skills_start, stop_headers)

        if skills_lines != ["N/A"]:
            skills_text = "\n".join(skills_lines)
            skills = self.extract_skills(skills_text)

        else:
            skills = []

        return {"text": text, "education": edu_data, "skills": skills}