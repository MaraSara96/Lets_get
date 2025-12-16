# Resume Agent Configuration

# API Keys (set as environment variables)
# export RAPIDAPI_KEY="your_rapidapi_key"
# export ANTHROPIC_API_KEY="your_anthropic_key"

# Job Search Queries
# Add your preferred job searches here
SEARCHES = [
    {
        "query": "software engineer in San Francisco",
        "date_posted": "week",
        "employment_types": "FULLTIME",
        "remote_jobs_only": "false"
    },
    {
        "query": "python developer remote",
        "date_posted": "week",
        "employment_types": "FULLTIME",
        "remote_jobs_only": "true"
    },
    {
        "query": "machine learning engineer",
        "date_posted": "3days",
        "employment_types": "FULLTIME"
    }
]

# Advanced Filters (optional)
# date_posted: all, today, 3days, week, month
# employment_types: FULLTIME, CONTRACTOR, PARTTIME, INTERN
# job_requirements: under_3_years_experience, more_than_3_years_experience, no_experience, no_degree
# remote_jobs_only: true, false
# company_types: COMPUTER_HARDWARE, FINANCE, HOSPITAL

# Agent Settings
AUTO_CONVERT_TO_DOCX = True  # Automatically convert JSON resumes to DOCX
DELAY_BETWEEN_JOBS = 2  # Seconds to wait between processing jobs
MAX_JOBS_PER_RUN = 20  # Maximum number of new jobs to process per run
