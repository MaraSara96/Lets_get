#!/usr/bin/env python3
"""
Automatic Resume Editor Agent
Monitors job postings and tailors your resume automatically
"""

import os
import json
import time
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import requests
from pathlib import Path


class ResumeAgent:
    def __init__(self, rapidapi_key: str, anthropic_api_key: str):
        self.rapidapi_key = rapidapi_key
        self.anthropic_api_key = anthropic_api_key
        self.db_path = "resume_agent.db"
        self.base_resume_path = "base_resume.json"
        self.output_dir = Path("tailored_resumes")
        self.output_dir.mkdir(exist_ok=True)
        
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database for tracking jobs and resumes"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY,
                title TEXT,
                company TEXT,
                location TEXT,
                description TEXT,
                requirements TEXT,
                url TEXT,
                posted_date TEXT,
                fetched_at TEXT,
                resume_created INTEGER DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT,
                resume_path TEXT,
                created_at TEXT,
                FOREIGN KEY (job_id) REFERENCES jobs(job_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def search_jobs(self, query: str, num_pages: int = 1, **filters) -> List[Dict]:
        """Search for jobs using JSearch API"""
        print(f"🔍 Searching for jobs: {query}")
        
        url = "https://jsearch.p.rapidapi.com/search"
        
        params = {
            "query": query,
            "page": "1",
            "num_pages": str(num_pages)
        }
        params.update(filters)
        
        headers = {
            "X-RapidAPI-Key": self.rapidapi_key,
            "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
        }
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") == "OK":
                jobs = data.get("data", [])
                print(f"✅ Found {len(jobs)} jobs")
                return jobs
            else:
                print(f"❌ API Error: {data.get('status')}")
                return []
        
        except Exception as e:
            print(f"❌ Error fetching jobs: {e}")
            return []
    
    def save_job_to_db(self, job: Dict) -> bool:
        """Save job to database if it's new"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT job_id FROM jobs WHERE job_id = ?", (job['job_id'],))
            if cursor.fetchone():
                conn.close()
                return False  # Job already exists
            
            cursor.execute('''
                INSERT INTO jobs (
                    job_id, title, company, location, description, 
                    requirements, url, posted_date, fetched_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                job['job_id'],
                job.get('job_title', ''),
                job.get('employer_name', ''),
                f"{job.get('job_city', '')}, {job.get('job_state', '')}",
                job.get('job_description', ''),
                json.dumps(job.get('job_required_skills', [])),
                job.get('job_apply_link', ''),
                job.get('job_posted_at_datetime_utc', ''),
                datetime.now().isoformat()
            ))
            
            conn.commit()
            conn.close()
            return True  # New job saved
        
        except Exception as e:
            print(f"❌ Error saving job: {e}")
            conn.close()
            return False
    
    def analyze_job_with_ai(self, job: Dict) -> Dict:
        """Use Claude to analyze job requirements and extract key information"""
        print(f"🤖 Analyzing job with AI: {job.get('job_title', 'Unknown')}")
        
        prompt = f"""Analyze this job posting and extract key information for resume tailoring:

Job Title: {job.get('job_title', '')}
Company: {job.get('employer_name', '')}
Description: {job.get('job_description', '')[:3000]}

Extract and return a JSON object with:
1. key_skills: Top 10 most important technical skills mentioned
2. required_experience: Years and type of experience needed
3. key_responsibilities: Top 5 main responsibilities
4. important_keywords: 15 keywords to include in resume
5. company_culture: Brief culture description if mentioned
6. tone: Professional tone to use (formal/casual/technical)

Return ONLY valid JSON, no other text."""

        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": self.anthropic_api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
        
        data = {
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 2000,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            result = response.json()
            
            content = result['content'][0]['text']
            # Extract JSON from response
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            
            analysis = json.loads(content.strip())
            print("✅ Job analysis complete")
            return analysis
        
        except Exception as e:
            print(f"❌ Error analyzing job: {e}")
            return {
                "key_skills": [],
                "required_experience": "Unknown",
                "key_responsibilities": [],
                "important_keywords": [],
                "company_culture": "",
                "tone": "professional"
            }
    
    def tailor_resume_with_ai(self, base_resume: Dict, job: Dict, analysis: Dict) -> Dict:
        """Use Claude to tailor resume for specific job"""
        print(f"✏️  Tailoring resume for: {job.get('job_title', 'Unknown')}")
        
        prompt = f"""You are an expert resume writer. Tailor this resume for the specific job posting.

BASE RESUME:
{json.dumps(base_resume, indent=2)}

JOB POSTING:
Title: {job.get('job_title', '')}
Company: {job.get('employer_name', '')}
Location: {job.get('job_city', '')}, {job.get('job_state', '')}

JOB ANALYSIS:
{json.dumps(analysis, indent=2)}

INSTRUCTIONS:
1. Keep all factual information accurate - don't make up experience
2. Reorder and emphasize relevant skills and experiences
3. Add relevant keywords naturally throughout
4. Optimize the summary/objective for this specific role
5. Highlight projects and achievements that match the job requirements
6. Adjust tone to match: {analysis.get('tone', 'professional')}
7. Ensure ATS-friendly formatting with proper keywords

Return the tailored resume in the SAME JSON structure as the input.
Return ONLY valid JSON, no other text."""

        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": self.anthropic_api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
        
        data = {
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 4000,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=90)
            response.raise_for_status()
            result = response.json()
            
            content = result['content'][0]['text']
            # Extract JSON from response
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            
            tailored_resume = json.loads(content.strip())
            print("✅ Resume tailored successfully")
            return tailored_resume
        
        except Exception as e:
            print(f"❌ Error tailoring resume: {e}")
            return base_resume
    
    def save_resume(self, resume: Dict, job: Dict, format: str = "json") -> str:
        """Save tailored resume to file"""
        company = job.get('employer_name', 'Unknown').replace(' ', '_')
        job_title = job.get('job_title', 'Position').replace(' ', '_')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        filename = f"{company}_{job_title}_{timestamp}.{format}"
        filepath = self.output_dir / filename
        
        if format == "json":
            with open(filepath, 'w') as f:
                json.dump(resume, f, indent=2)
        
        # Mark job as having resume created
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE jobs SET resume_created = 1 WHERE job_id = ?",
            (job['job_id'],)
        )
        cursor.execute(
            "INSERT INTO resumes (job_id, resume_path, created_at) VALUES (?, ?, ?)",
            (job['job_id'], str(filepath), datetime.now().isoformat())
        )
        conn.commit()
        conn.close()
        
        print(f"💾 Resume saved: {filepath}")
        return str(filepath)
    
    def process_new_jobs(self, query: str, base_resume: Dict, **filters):
        """Main workflow: search jobs and create tailored resumes"""
        print(f"\n{'='*60}")
        print(f"🚀 Starting Resume Agent")
        print(f"{'='*60}\n")
        
        # Search for jobs
        jobs = self.search_jobs(query, **filters)
        
        if not jobs:
            print("❌ No jobs found")
            return
        
        new_jobs_count = 0
        resumes_created = 0
        
        for job in jobs:
            # Check if job is new
            is_new = self.save_job_to_db(job)
            
            if not is_new:
                continue
            
            new_jobs_count += 1
            print(f"\n📋 New Job Found:")
            print(f"   Title: {job.get('job_title', 'Unknown')}")
            print(f"   Company: {job.get('employer_name', 'Unknown')}")
            print(f"   Location: {job.get('job_city', '')}, {job.get('job_state', '')}")
            
            # Analyze job
            analysis = self.analyze_job_with_ai(job)
            
            # Tailor resume
            tailored_resume = self.tailor_resume_with_ai(base_resume, job, analysis)
            
            # Save resume
            resume_path = self.save_resume(tailored_resume, job)
            resumes_created += 1
            
            # Be nice to APIs
            time.sleep(2)
        
        print(f"\n{'='*60}")
        print(f"✅ Processing Complete!")
        print(f"   New jobs found: {new_jobs_count}")
        print(f"   Resumes created: {resumes_created}")
        print(f"{'='*60}\n")
    
    def load_base_resume(self) -> Dict:
        """Load base resume from file"""
        if not os.path.exists(self.base_resume_path):
            print("❌ Base resume not found. Creating template...")
            template = self.create_resume_template()
            with open(self.base_resume_path, 'w') as f:
                json.dump(template, f, indent=2)
            return template
        
        with open(self.base_resume_path, 'r') as f:
            return json.load(f)
    
    def create_resume_template(self) -> Dict:
        """Create a resume template"""
        return {
            "personal_info": {
                "name": "Your Name",
                "email": "your.email@example.com",
                "phone": "+1-234-567-8900",
                "location": "San Francisco, CA",
                "linkedin": "linkedin.com/in/yourprofile",
                "github": "github.com/yourusername",
                "website": "yourwebsite.com"
            },
            "summary": "Experienced professional with expertise in...",
            "skills": {
                "technical": ["Python", "JavaScript", "SQL", "AWS"],
                "tools": ["Git", "Docker", "Jenkins"],
                "soft_skills": ["Leadership", "Communication", "Problem Solving"]
            },
            "experience": [
                {
                    "title": "Senior Software Engineer",
                    "company": "Tech Company",
                    "location": "San Francisco, CA",
                    "dates": "Jan 2020 - Present",
                    "achievements": [
                        "Led development of microservices architecture",
                        "Improved system performance by 40%",
                        "Mentored 5 junior developers"
                    ]
                }
            ],
            "education": [
                {
                    "degree": "Bachelor of Science in Computer Science",
                    "school": "University Name",
                    "graduation": "2019",
                    "gpa": "3.8/4.0"
                }
            ],
            "projects": [
                {
                    "name": "Project Name",
                    "description": "Built a web application that...",
                    "technologies": ["React", "Node.js", "MongoDB"],
                    "url": "github.com/username/project"
                }
            ],
            "certifications": [
                "AWS Certified Solutions Architect",
                "Google Cloud Professional"
            ]
        }
    
    def get_stats(self):
        """Get statistics about jobs and resumes"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM jobs")
        total_jobs = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM jobs WHERE resume_created = 1")
        jobs_with_resumes = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM resumes")
        total_resumes = cursor.fetchone()[0]
        
        conn.close()
        
        print(f"\n📊 Resume Agent Statistics:")
        print(f"   Total jobs tracked: {total_jobs}")
        print(f"   Jobs with resumes: {jobs_with_resumes}")
        print(f"   Total resumes created: {total_resumes}\n")


def main():
    """Main entry point"""
    # Configuration
    RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "your_rapidapi_key_here")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "your_anthropic_key_here")
    
    if RAPIDAPI_KEY == "your_rapidapi_key_here" or ANTHROPIC_API_KEY == "your_anthropic_key_here":
        print("⚠️  Please set your API keys in environment variables:")
        print("   export RAPIDAPI_KEY='your_key'")
        print("   export ANTHROPIC_API_KEY='your_key'")
        return
    
    # Initialize agent
    agent = ResumeAgent(RAPIDAPI_KEY, ANTHROPIC_API_KEY)
    
    # Load base resume
    base_resume = agent.load_base_resume()
    
    # Define job search criteria
    searches = [
        {
            "query": "software engineer in San Francisco",
            "date_posted": "week",
            "employment_types": "FULLTIME"
        },
        {
            "query": "python developer remote",
            "remote_jobs_only": "true",
            "date_posted": "week"
        }
    ]
    
    # Process jobs for each search
    for search in searches:
        query = search.pop("query")
        agent.process_new_jobs(query, base_resume, **search)
    
    # Show statistics
    agent.get_stats()


if __name__ == "__main__":
    main()
