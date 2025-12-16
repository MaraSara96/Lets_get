#!/usr/bin/env python3
"""
Example usage of Resume Agent
Run this after setting up your API keys and base resume
"""

import os
from resume_agent import ResumeAgent

def main():
    # Get API keys from environment
    rapidapi_key = os.getenv("RAPIDAPI_KEY")
    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not rapidapi_key or not anthropic_api_key:
        print("❌ Error: API keys not found!")
        print("\nPlease set environment variables:")
        print("  export RAPIDAPI_KEY='your_rapidapi_key'")
        print("  export ANTHROPIC_API_KEY='your_anthropic_key'")
        return
    
    # Initialize agent
    print("🤖 Initializing Resume Agent...")
    agent = ResumeAgent(rapidapi_key, anthropic_api_key)
    
    # Load base resume
    print("📄 Loading base resume...")
    base_resume = agent.load_base_resume()
    
    # Define your job searches
    searches = [
        # Example 1: Software Engineer in specific city
        {
            "query": "software engineer in San Francisco",
            "date_posted": "week",
            "employment_types": "FULLTIME"
        },
        
        # Example 2: Remote Python Developer
        {
            "query": "python developer remote",
            "remote_jobs_only": "true",
            "date_posted": "week",
            "employment_types": "FULLTIME"
        },
        
        # Example 3: Data Scientist with specific requirements
        {
            "query": "data scientist",
            "date_posted": "3days",
            "job_requirements": "more_than_3_years_experience"
        },
        
        # Example 4: Frontend Developer at specific company
        {
            "query": "frontend developer at Google",
            "date_posted": "week"
        }
    ]
    
    # Process each search
    for i, search in enumerate(searches, 1):
        print(f"\n{'='*60}")
        print(f"Processing Search {i}/{len(searches)}")
        print(f"{'='*60}")
        
        query = search.pop("query")
        agent.process_new_jobs(query, base_resume, **search)
    
    # Show statistics
    print("\n" + "="*60)
    print("Final Statistics")
    print("="*60)
    agent.get_stats()
    
    print("\n✅ All done! Check the 'tailored_resumes' folder for your new resumes.")
    print("\n💡 Tips:")
    print("  - Review each resume before submitting")
    print("  - Convert JSON to DOCX: python resume_to_docx.py <json_file>")
    print("  - Update your base resume regularly")
    print("  - Adjust search criteria in config.py")

if __name__ == "__main__":
    main()
