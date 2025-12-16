#!/usr/bin/env python3
"""
Resume Agent CLI - Interactive command-line interface
"""

import os
import sys
import json
from pathlib import Path
from resume_agent import ResumeAgent
from resume_to_docx import convert_json_to_docx


def print_banner():
    print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║           🤖 AUTOMATIC RESUME EDITOR AGENT 🤖            ║
║                                                          ║
║         AI-Powered Job Search & Resume Tailoring         ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    """)


def check_setup():
    """Check if API keys are configured"""
    rapidapi_key = os.getenv("RAPIDAPI_KEY")
    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not rapidapi_key or not anthropic_api_key:
        print("❌ Error: API keys not found!\n")
        print("Please set environment variables:")
        print("  export RAPIDAPI_KEY='your_rapidapi_key'")
        print("  export ANTHROPIC_API_KEY='your_anthropic_key'\n")
        return None, None
    
    return rapidapi_key, anthropic_api_key


def show_menu():
    """Display main menu"""
    print("\n" + "="*60)
    print("MAIN MENU")
    print("="*60)
    print("1. 🔍 Search for jobs and create resumes")
    print("2. 📊 View statistics")
    print("3. 📄 Convert JSON resumes to DOCX")
    print("4. 📝 Create/Edit base resume")
    print("5. ⚙️  Configure search criteria")
    print("6. 🗄️  View database")
    print("7. ❌ Exit")
    print("="*60)


def search_jobs(agent, base_resume):
    """Interactive job search"""
    print("\n" + "="*60)
    print("JOB SEARCH")
    print("="*60)
    
    query = input("\nEnter job search query (e.g., 'software engineer in NYC'): ").strip()
    if not query:
        print("❌ Query cannot be empty!")
        return
    
    print("\nFilters (press Enter to skip):")
    date_posted = input("  Date posted (today/3days/week/month) [week]: ").strip() or "week"
    remote_only = input("  Remote only? (yes/no) [no]: ").strip().lower() == "yes"
    employment_type = input("  Employment type (FULLTIME/PARTTIME/CONTRACTOR) [FULLTIME]: ").strip() or "FULLTIME"
    
    filters = {
        "date_posted": date_posted,
        "employment_types": employment_type
    }
    
    if remote_only:
        filters["remote_jobs_only"] = "true"
    
    print("\n🚀 Starting job search...")
    agent.process_new_jobs(query, base_resume, **filters)


def view_stats(agent):
    """View agent statistics"""
    agent.get_stats()
    
    # Show recent jobs
    import sqlite3
    conn = sqlite3.connect(agent.db_path)
    cursor = conn.cursor()
    
    print("\n📋 Recent Jobs:")
    print("-" * 60)
    cursor.execute("""
        SELECT title, company, location, resume_created 
        FROM jobs 
        ORDER BY fetched_at DESC 
        LIMIT 10
    """)
    
    for row in cursor.fetchall():
        status = "✅" if row[3] else "⏳"
        print(f"{status} {row[0]} @ {row[1]} ({row[2]})")
    
    conn.close()


def convert_resumes():
    """Convert JSON resumes to DOCX"""
    print("\n" + "="*60)
    print("CONVERT RESUMES TO DOCX")
    print("="*60)
    
    resume_dir = Path("tailored_resumes")
    if not resume_dir.exists():
        print("❌ No resumes found!")
        return
    
    json_files = list(resume_dir.glob("*.json"))
    if not json_files:
        print("❌ No JSON resumes found!")
        return
    
    print(f"\nFound {len(json_files)} JSON resume(s)")
    print("\nOptions:")
    print("1. Convert all")
    print("2. Convert specific file")
    
    choice = input("\nChoice: ").strip()
    
    if choice == "1":
        for json_file in json_files:
            try:
                docx_path = json_file.with_suffix('.docx')
                if docx_path.exists():
                    print(f"⏭️  Skipping {json_file.name} (DOCX exists)")
                    continue
                
                convert_json_to_docx(str(json_file), str(docx_path))
            except Exception as e:
                print(f"❌ Error converting {json_file.name}: {e}")
    
    elif choice == "2":
        print("\nAvailable JSON files:")
        for i, json_file in enumerate(json_files, 1):
            print(f"{i}. {json_file.name}")
        
        file_num = input("\nEnter file number: ").strip()
        try:
            file_idx = int(file_num) - 1
            if 0 <= file_idx < len(json_files):
                json_file = json_files[file_idx]
                docx_path = json_file.with_suffix('.docx')
                convert_json_to_docx(str(json_file), str(docx_path))
            else:
                print("❌ Invalid file number!")
        except ValueError:
            print("❌ Invalid input!")


def edit_base_resume(agent):
    """Create or edit base resume"""
    print("\n" + "="*60)
    print("BASE RESUME EDITOR")
    print("="*60)
    
    if os.path.exists(agent.base_resume_path):
        print(f"\n✅ Found existing resume: {agent.base_resume_path}")
        print("\nOptions:")
        print("1. View current resume")
        print("2. Edit resume (opens in editor)")
        print("3. Create new template")
        
        choice = input("\nChoice: ").strip()
        
        if choice == "1":
            with open(agent.base_resume_path, 'r') as f:
                resume = json.load(f)
            print("\n" + json.dumps(resume, indent=2))
        
        elif choice == "2":
            editor = os.getenv('EDITOR', 'nano')
            os.system(f"{editor} {agent.base_resume_path}")
        
        elif choice == "3":
            confirm = input("⚠️  This will overwrite your current resume. Continue? (yes/no): ")
            if confirm.lower() == "yes":
                template = agent.create_resume_template()
                with open(agent.base_resume_path, 'w') as f:
                    json.dump(template, f, indent=2)
                print("✅ New template created!")
    else:
        print("\n❌ No base resume found. Creating template...")
        template = agent.create_resume_template()
        with open(agent.base_resume_path, 'w') as f:
            json.dump(template, f, indent=2)
        print(f"✅ Template created: {agent.base_resume_path}")
        print("\n💡 Edit this file with your actual information!")


def configure_searches():
    """Configure search criteria"""
    print("\n" + "="*60)
    print("CONFIGURE SEARCHES")
    print("="*60)
    
    print("\n📝 Edit config.py to customize your job searches")
    print("\nExample configuration:")
    print("""
SEARCHES = [
    {
        "query": "software engineer in San Francisco",
        "date_posted": "week",
        "employment_types": "FULLTIME"
    },
    {
        "query": "python developer remote",
        "remote_jobs_only": "true"
    }
]
    """)
    
    choice = input("\nOpen config.py in editor? (yes/no): ").strip().lower()
    if choice == "yes":
        editor = os.getenv('EDITOR', 'nano')
        os.system(f"{editor} config.py")


def view_database(agent):
    """View database contents"""
    import sqlite3
    
    print("\n" + "="*60)
    print("DATABASE VIEWER")
    print("="*60)
    
    conn = sqlite3.connect(agent.db_path)
    cursor = conn.cursor()
    
    print("\n1. All jobs")
    print("2. Jobs with resumes")
    print("3. Jobs without resumes")
    print("4. Recent resumes")
    
    choice = input("\nChoice: ").strip()
    
    if choice == "1":
        cursor.execute("SELECT title, company, location, posted_date FROM jobs ORDER BY fetched_at DESC")
        print("\n📋 All Jobs:")
        print("-" * 60)
        for row in cursor.fetchall():
            print(f"• {row[0]} @ {row[1]} ({row[2]}) - Posted: {row[3]}")
    
    elif choice == "2":
        cursor.execute("""
            SELECT j.title, j.company, r.resume_path, r.created_at 
            FROM jobs j 
            JOIN resumes r ON j.job_id = r.job_id 
            ORDER BY r.created_at DESC
        """)
        print("\n✅ Jobs with Resumes:")
        print("-" * 60)
        for row in cursor.fetchall():
            print(f"• {row[0]} @ {row[1]}")
            print(f"  Resume: {row[2]}")
            print(f"  Created: {row[3]}\n")
    
    elif choice == "3":
        cursor.execute("SELECT title, company, location FROM jobs WHERE resume_created = 0")
        print("\n⏳ Jobs without Resumes:")
        print("-" * 60)
        for row in cursor.fetchall():
            print(f"• {row[0]} @ {row[1]} ({row[2]})")
    
    elif choice == "4":
        cursor.execute("""
            SELECT j.title, j.company, r.resume_path, r.created_at 
            FROM resumes r 
            JOIN jobs j ON r.job_id = j.job_id 
            ORDER BY r.created_at DESC 
            LIMIT 10
        """)
        print("\n📄 Recent Resumes:")
        print("-" * 60)
        for row in cursor.fetchall():
            print(f"• {row[0]} @ {row[1]}")
            print(f"  {Path(row[2]).name} - {row[3]}\n")
    
    conn.close()


def main():
    """Main CLI loop"""
    print_banner()
    
    # Check setup
    rapidapi_key, anthropic_api_key = check_setup()
    if not rapidapi_key or not anthropic_api_key:
        sys.exit(1)
    
    # Initialize agent
    agent = ResumeAgent(rapidapi_key, anthropic_api_key)
    
    # Load base resume
    base_resume = agent.load_base_resume()
    
    while True:
        show_menu()
        choice = input("\nEnter choice (1-7): ").strip()
        
        if choice == "1":
            search_jobs(agent, base_resume)
        elif choice == "2":
            view_stats(agent)
        elif choice == "3":
            convert_resumes()
        elif choice == "4":
            edit_base_resume(agent)
        elif choice == "5":
            configure_searches()
        elif choice == "6":
            view_database(agent)
        elif choice == "7":
            print("\n👋 Goodbye! Happy job hunting!")
            break
        else:
            print("❌ Invalid choice!")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)
