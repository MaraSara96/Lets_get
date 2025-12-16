#!/usr/bin/env python3
"""
Resume to DOCX Converter
Converts JSON resumes to professional DOCX format
"""

import json
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


class ResumeDocxConverter:
    def __init__(self):
        self.doc = None
    
    def create_docx(self, resume_json: dict, output_path: str):
        """Convert JSON resume to DOCX"""
        self.doc = Document()
        
        # Set up margins
        sections = self.doc.sections
        for section in sections:
            section.top_margin = Inches(0.5)
            section.bottom_margin = Inches(0.5)
            section.left_margin = Inches(0.75)
            section.right_margin = Inches(0.75)
        
        # Add header with personal info
        self._add_header(resume_json.get('personal_info', {}))
        
        # Add summary
        if 'summary' in resume_json:
            self._add_section('PROFESSIONAL SUMMARY', resume_json['summary'])
        
        # Add skills
        if 'skills' in resume_json:
            self._add_skills_section(resume_json['skills'])
        
        # Add experience
        if 'experience' in resume_json:
            self._add_experience_section(resume_json['experience'])
        
        # Add education
        if 'education' in resume_json:
            self._add_education_section(resume_json['education'])
        
        # Add projects
        if 'projects' in resume_json:
            self._add_projects_section(resume_json['projects'])
        
        # Add certifications
        if 'certifications' in resume_json:
            self._add_certifications_section(resume_json['certifications'])
        
        # Save document
        self.doc.save(output_path)
        print(f"✅ DOCX created: {output_path}")
    
    def _add_header(self, personal_info: dict):
        """Add header with name and contact information"""
        # Name
        name_para = self.doc.add_paragraph()
        name_run = name_para.add_run(personal_info.get('name', 'Your Name'))
        name_run.font.size = Pt(20)
        name_run.font.bold = True
        name_run.font.color.rgb = RGBColor(0, 51, 102)
        name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Contact info
        contact_parts = []
        if 'email' in personal_info:
            contact_parts.append(personal_info['email'])
        if 'phone' in personal_info:
            contact_parts.append(personal_info['phone'])
        if 'location' in personal_info:
            contact_parts.append(personal_info['location'])
        
        contact_para = self.doc.add_paragraph(' | '.join(contact_parts))
        contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        contact_para.runs[0].font.size = Pt(10)
        
        # Links
        link_parts = []
        if 'linkedin' in personal_info:
            link_parts.append(personal_info['linkedin'])
        if 'github' in personal_info:
            link_parts.append(personal_info['github'])
        if 'website' in personal_info:
            link_parts.append(personal_info['website'])
        
        if link_parts:
            links_para = self.doc.add_paragraph(' | '.join(link_parts))
            links_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            links_para.runs[0].font.size = Pt(9)
            links_para.runs[0].font.color.rgb = RGBColor(0, 102, 204)
        
        # Add spacing
        self.doc.add_paragraph()
    
    def _add_section(self, title: str, content: str = None):
        """Add a section header"""
        heading = self.doc.add_paragraph()
        heading_run = heading.add_run(title)
        heading_run.font.size = Pt(12)
        heading_run.font.bold = True
        heading_run.font.color.rgb = RGBColor(0, 51, 102)
        
        # Add horizontal line
        heading.add_run('\n')
        border_run = heading.add_run('_' * 80)
        border_run.font.size = Pt(8)
        border_run.font.color.rgb = RGBColor(200, 200, 200)
        
        if content:
            para = self.doc.add_paragraph(content)
            para.runs[0].font.size = Pt(10)
            self.doc.add_paragraph()
    
    def _add_skills_section(self, skills: dict):
        """Add skills section"""
        self._add_section('SKILLS')
        
        for category, skill_list in skills.items():
            if skill_list:
                category_name = category.replace('_', ' ').title()
                para = self.doc.add_paragraph()
                
                # Category name
                category_run = para.add_run(f"{category_name}: ")
                category_run.font.bold = True
                category_run.font.size = Pt(10)
                
                # Skills
                skills_text = ', '.join(skill_list) if isinstance(skill_list, list) else skill_list
                skills_run = para.add_run(skills_text)
                skills_run.font.size = Pt(10)
        
        self.doc.add_paragraph()
    
    def _add_experience_section(self, experiences: list):
        """Add experience section"""
        self._add_section('PROFESSIONAL EXPERIENCE')
        
        for exp in experiences:
            # Job title and company
            title_para = self.doc.add_paragraph()
            title_run = title_para.add_run(exp.get('title', 'Position'))
            title_run.font.bold = True
            title_run.font.size = Pt(11)
            
            # Company and dates
            company_para = self.doc.add_paragraph()
            company_run = company_para.add_run(
                f"{exp.get('company', 'Company')} | {exp.get('location', '')} | {exp.get('dates', '')}"
            )
            company_run.font.size = Pt(10)
            company_run.font.italic = True
            
            # Achievements
            for achievement in exp.get('achievements', []):
                bullet_para = self.doc.add_paragraph(achievement, style='List Bullet')
                bullet_para.runs[0].font.size = Pt(10)
            
            self.doc.add_paragraph()
    
    def _add_education_section(self, education: list):
        """Add education section"""
        self._add_section('EDUCATION')
        
        for edu in education:
            # Degree
            degree_para = self.doc.add_paragraph()
            degree_run = degree_para.add_run(edu.get('degree', 'Degree'))
            degree_run.font.bold = True
            degree_run.font.size = Pt(10)
            
            # School and graduation
            school_para = self.doc.add_paragraph()
            school_text = f"{edu.get('school', 'University')} | {edu.get('graduation', '')}"
            if 'gpa' in edu:
                school_text += f" | GPA: {edu['gpa']}"
            school_run = school_para.add_run(school_text)
            school_run.font.size = Pt(10)
            school_run.font.italic = True
        
        self.doc.add_paragraph()
    
    def _add_projects_section(self, projects: list):
        """Add projects section"""
        self._add_section('PROJECTS')
        
        for project in projects:
            # Project name
            name_para = self.doc.add_paragraph()
            name_run = name_para.add_run(project.get('name', 'Project'))
            name_run.font.bold = True
            name_run.font.size = Pt(10)
            
            if 'url' in project:
                url_run = name_para.add_run(f" | {project['url']}")
                url_run.font.size = Pt(9)
                url_run.font.color.rgb = RGBColor(0, 102, 204)
            
            # Description
            if 'description' in project:
                desc_para = self.doc.add_paragraph(project['description'])
                desc_para.runs[0].font.size = Pt(10)
            
            # Technologies
            if 'technologies' in project:
                tech_para = self.doc.add_paragraph()
                tech_run = tech_para.add_run('Technologies: ')
                tech_run.font.italic = True
                tech_run.font.size = Pt(9)
                
                tech_list = ', '.join(project['technologies']) if isinstance(project['technologies'], list) else project['technologies']
                tech_value = tech_para.add_run(tech_list)
                tech_value.font.size = Pt(9)
            
            self.doc.add_paragraph()
    
    def _add_certifications_section(self, certifications: list):
        """Add certifications section"""
        self._add_section('CERTIFICATIONS')
        
        for cert in certifications:
            bullet_para = self.doc.add_paragraph(cert, style='List Bullet')
            bullet_para.runs[0].font.size = Pt(10)
        
        self.doc.add_paragraph()


def convert_json_to_docx(json_path: str, output_path: str = None):
    """Convert a JSON resume to DOCX"""
    # Load JSON
    with open(json_path, 'r') as f:
        resume_data = json.load(f)
    
    # Generate output path if not provided
    if output_path is None:
        json_file = Path(json_path)
        output_path = json_file.with_suffix('.docx')
    
    # Convert
    converter = ResumeDocxConverter()
    converter.create_docx(resume_data, str(output_path))
    
    return str(output_path)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python resume_to_docx.py <json_resume_path> [output_path]")
        sys.exit(1)
    
    json_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    convert_json_to_docx(json_path, output_path)
