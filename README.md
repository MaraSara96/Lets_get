# 🤖 Automatic Resume Editor Agent

An intelligent agent that automatically monitors job postings and creates tailored resumes for each position using AI.

## ✨ Features

- 🔍 **Automatic Job Monitoring** - Searches multiple job boards via JSearch API
- 🤖 **AI-Powered Analysis** - Uses Claude AI to analyze job requirements
- ✏️ **Smart Resume Tailoring** - Automatically customizes your resume for each job
- 💾 **Multiple Formats** - Generates both JSON and professional DOCX files
- 📊 **Job Tracking** - SQLite database tracks all jobs and resumes
- 🎯 **ATS-Optimized** - Includes relevant keywords for Applicant Tracking Systems

## 🚀 Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### 2. Get API Keys

**JSearch API (RapidAPI):**
1. Sign up at https://rapidapi.com
2. Subscribe to JSearch API: https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
3. Copy your RapidAPI key

**Anthropic API:**
1. Sign up at https://console.anthropic.com
2. Create an API key
3. Copy your Anthropic API key

### 3. Set Environment Variables

```bash
export RAPIDAPI_KEY="your_rapidapi_key_here"
export ANTHROPIC_API_KEY="your_anthropic_key_here"
```

Or create a `.env` file:
```
RAPIDAPI_KEY=your_rapidapi_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
```

### 4. Configure Your Base Resume

Edit `base_resume.json` with your actual information:

```json
{
  "personal_info": {
    "name": "Your Name",
    "email": "your.email@example.com",
    "phone": "+1-234-567-8900",
    "location": "San Francisco, CA",
    "linkedin": "linkedin.com/in/yourprofile",
    "github": "github.com/yourusername"
  },
  "summary": "Your professional summary...",
  "skills": {
    "technical": ["Python", "JavaScript", "SQL"],
    "tools": ["Git", "Docker", "AWS"],
    "soft_skills": ["Leadership", "Communication"]
  },
  "experience": [
    {
      "title": "Senior Software Engineer",
      "company": "Tech Company",
      "location": "San Francisco, CA",
      "dates": "Jan 2020 - Present",
      "achievements": [
        "Led development of microservices architecture",
        "Improved system performance by 40%"
      ]
    }
  ],
  "education": [...],
  "projects": [...],
  "certifications": [...]
}
```

### 5. Customize Job Searches

Edit `config.py` to customize your job searches:

```python
SEARCHES = [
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
```

### 6. Run the Agent

```bash
python resume_agent.py
```

## 📖 Usage

### Basic Usage

```python
from resume_agent import ResumeAgent

# Initialize
agent = ResumeAgent(rapidapi_key, anthropic_api_key)

# Load your base resume
base_resume = agent.load_base_resume()

# Search and process jobs
agent.process_new_jobs(
    "software engineer in New York",
    base_resume,
    date_posted="week",
    remote_jobs_only="true"
)
```

### Convert JSON to DOCX

```bash
# Convert a single resume
python resume_to_docx.py tailored_resumes/Company_Position_20231215.json

# Or use in Python
from resume_to_docx import convert_json_to_docx
convert_json_to_docx("resume.json", "resume.docx")
```

### Check Statistics

```python
agent.get_stats()
```

## 🎯 Search Parameters

### Query Format
- `"job title in location"` - e.g., "software engineer in San Francisco"
- `"job title remote"` - e.g., "python developer remote"
- `"job title at company"` - e.g., "data scientist at Google"

### Available Filters

| Parameter | Options | Description |
|-----------|---------|-------------|
| `date_posted` | all, today, 3days, week, month | How recent the job posting is |
| `employment_types` | FULLTIME, CONTRACTOR, PARTTIME, INTERN | Type of employment |
| `remote_jobs_only` | true, false | Filter for remote positions |
| `job_requirements` | under_3_years_experience, more_than_3_years_experience, no_experience, no_degree | Experience requirements |
| `company_types` | COMPUTER_HARDWARE, FINANCE, HOSPITAL, etc. | Industry filters |

## 📁 Project Structure

```
resume-agent/
├── resume_agent.py          # Main agent script
├── resume_to_docx.py        # DOCX converter
├── config.py                # Configuration file
├── requirements.txt         # Python dependencies
├── base_resume.json         # Your base resume (you create this)
├── resume_agent.db          # SQLite database (auto-created)
└── tailored_resumes/        # Output directory (auto-created)
    ├── Google_SWE_20231215_120000.json
    ├── Google_SWE_20231215_120000.docx
    └── ...
```

## 🔄 Workflow

1. **Job Search** - Agent searches job boards using your criteria
2. **Job Analysis** - Claude AI analyzes each job posting to extract:
   - Key required skills
   - Important keywords
   - Experience requirements
   - Responsibilities
   - Company culture/tone
3. **Resume Tailoring** - Claude AI customizes your resume:
   - Reorders relevant experience
   - Emphasizes matching skills
   - Includes job-specific keywords
   - Adjusts tone and language
   - Maintains factual accuracy
4. **Output Generation** - Creates files:
   - JSON format for easy editing
   - DOCX format for applications
5. **Database Tracking** - Tracks everything in SQLite

## 🎨 Customization

### Resume Template

The agent creates a default template on first run. Customize it with your real information:

```python
agent = ResumeAgent(rapidapi_key, anthropic_api_key)
template = agent.create_resume_template()
# Edit template
# Save as base_resume.json
```

### AI Prompts

Modify the AI prompts in `resume_agent.py`:
- `analyze_job_with_ai()` - Job analysis prompt
- `tailor_resume_with_ai()` - Resume tailoring prompt

### DOCX Styling

Customize the DOCX output in `resume_to_docx.py`:
- Fonts, colors, sizes
- Section formatting
- Margins and spacing

## 🤖 Automation

### Cron Job (Run Daily)

```bash
# Add to crontab
0 9 * * * cd /path/to/resume-agent && /usr/bin/python3 resume_agent.py >> agent.log 2>&1
```

### GitHub Actions (Run on Schedule)

```yaml
name: Resume Agent
on:
  schedule:
    - cron: '0 9 * * *'  # Daily at 9 AM
  workflow_dispatch:

jobs:
  run-agent:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: python resume_agent.py
        env:
          RAPIDAPI_KEY: ${{ secrets.RAPIDAPI_KEY }}
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
```

## 💡 Tips

1. **Start Broad** - Begin with general searches, then refine
2. **Review Regularly** - Check generated resumes weekly
3. **Update Base Resume** - Keep your base resume current
4. **Customize Prompts** - Adjust AI prompts for your field
5. **Track Applications** - Use the database to avoid duplicates
6. **Multiple Searches** - Set up various search criteria
7. **Test First** - Try with a few jobs before automating

## 🔒 Privacy & Ethics

- ✅ Your data stays local (SQLite database)
- ✅ No false information added to resumes
- ✅ Only reorders and emphasizes existing experience
- ✅ Respects job site ToS (uses official APIs)
- ⚠️ Review all resumes before submitting
- ⚠️ Ensure factual accuracy

## 📊 Database Schema

```sql
-- Jobs table
CREATE TABLE jobs (
    job_id TEXT PRIMARY KEY,
    title TEXT,
    company TEXT,
    location TEXT,
    description TEXT,
    requirements TEXT,
    url TEXT,
    posted_date TEXT,
    fetched_at TEXT,
    resume_created INTEGER
);

-- Resumes table
CREATE TABLE resumes (
    id INTEGER PRIMARY KEY,
    job_id TEXT,
    resume_path TEXT,
    created_at TEXT
);
```

## 🐛 Troubleshooting

### API Errors
- Check API keys are set correctly
- Verify API subscription is active
- Check rate limits

### No Jobs Found
- Adjust search query
- Try different date ranges
- Check filters aren't too restrictive

### Resume Quality Issues
- Update base resume with more details
- Customize AI prompts
- Review and manually edit outputs

## 📝 License

MIT License - Use freely for personal and commercial projects

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📧 Support

For questions or issues:
- JSearch API: support@openwebninja.com
- Anthropic API: https://support.anthropic.com

---

**Happy Job Hunting! 🎉**
