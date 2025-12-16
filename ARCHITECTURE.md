# 🤖 Automatic Resume Editor Agent - System Architecture

## Overview
```
┌─────────────────────────────────────────────────────────────┐
│                    RESUME AGENT WORKFLOW                    │
└─────────────────────────────────────────────────────────────┘

        You Define                     
     Search Criteria                   
            │                          
            ▼                          
    ┌───────────────┐                 
    │  JSearch API  │◄────── "python developer remote"
    │ (Job Search)  │◄────── "date_posted=week"
    └───────┬───────┘◄────── "remote_only=true"
            │                          
            │ Returns 10-20 jobs       
            ▼                          
    ┌───────────────┐                 
    │   SQLite DB   │                 
    │ (Track Jobs)  │                 
    └───────┬───────┘                 
            │                          
            │ New jobs only            
            ▼                          
    ┌───────────────┐                 
    │  Claude API   │                 
    │ (Analyze Job) │                 
    └───────┬───────┘                 
            │                          
            │ Extract:                 
            │ • Skills                 
            │ • Keywords               
            │ • Requirements           
            ▼                          
    ┌───────────────┐                 
    │  Claude API   │                 
    │ (Tailor Resume)│                
    └───────┬───────┘                 
            │                          
            │ Creates optimized resume 
            ▼                          
    ┌───────────────┐                 
    │  Save Files   │                 
    │  JSON + DOCX  │                 
    └───────────────┘                 
            │                          
            ▼                          
    Your Resume Ready! 🎉            
```

## Data Flow

### 1. Job Discovery
```
User Input → JSearch API → Job Listings
         "software engineer NYC"
                 ↓
    [{job1}, {job2}, {job3}, ...]
```

### 2. Job Analysis (Claude AI)
```
Job Description → Claude Analyzes → Structured Data
                                          ↓
                                    {
                                      skills: [...],
                                      keywords: [...],
                                      tone: "technical",
                                      requirements: {...}
                                    }
```

### 3. Resume Tailoring (Claude AI)
```
Base Resume + Job Analysis → Claude Tailors → Customized Resume
                                                      ↓
                                            {
                                              summary: "optimized...",
                                              skills: [reordered],
                                              experience: [emphasized]
                                            }
```

### 4. Output Generation
```
Customized Resume → Generate Files → JSON + DOCX
                                          ↓
                              Company_Position_Date.json
                              Company_Position_Date.docx
```

## File Structure

```
resume-agent/
│
├── 📄 resume_agent.py          # Main orchestrator
│   ├── search_jobs()           # JSearch API integration
│   ├── analyze_job_with_ai()   # Claude job analysis
│   ├── tailor_resume_with_ai() # Claude resume tailoring
│   └── save_resume()           # File generation
│
├── 📄 resume_to_docx.py        # DOCX converter
│   └── ResumeDocxConverter     # Professional formatting
│
├── 📄 cli.py                   # Interactive interface
│   ├── Search jobs
│   ├── View stats
│   ├── Convert files
│   └── Manage database
│
├── 📄 config.py                # Configuration
│   └── SEARCHES = [...]        # Your job criteria
│
├── 📄 base_resume.json         # Your master resume
│   ├── personal_info
│   ├── summary
│   ├── skills
│   ├── experience
│   └── education
│
├── 📁 tailored_resumes/        # Output directory
│   ├── Google_SWE_*.json
│   ├── Google_SWE_*.docx
│   └── ...
│
└── 📄 resume_agent.db          # SQLite tracking
    ├── jobs table
    └── resumes table
```

## API Integration

### JSearch API (RapidAPI)
```python
GET https://jsearch.p.rapidapi.com/search
Headers:
  X-RapidAPI-Key: your_key
  X-RapidAPI-Host: jsearch.p.rapidapi.com
Params:
  query: "software engineer in NYC"
  date_posted: "week"
  remote_jobs_only: "true"
```

### Anthropic Claude API
```python
POST https://api.anthropic.com/v1/messages
Headers:
  x-api-key: your_key
  anthropic-version: "2023-06-01"
Body:
  model: "claude-sonnet-4-20250514"
  messages: [{role: "user", content: prompt}]
```

## Database Schema

```sql
┌─────────────────────────────────────┐
│              JOBS TABLE             │
├─────────────────────────────────────┤
│ job_id (PK)      TEXT               │
│ title            TEXT               │
│ company          TEXT               │
│ location         TEXT               │
│ description      TEXT               │
│ requirements     TEXT               │
│ url              TEXT               │
│ posted_date      TEXT               │
│ fetched_at       TEXT               │
│ resume_created   INTEGER (0/1)     │
└─────────────────────────────────────┘
                 │
                 │ 1:N
                 │
                 ▼
┌─────────────────────────────────────┐
│           RESUMES TABLE             │
├─────────────────────────────────────┤
│ id (PK)          INTEGER            │
│ job_id (FK)      TEXT               │
│ resume_path      TEXT               │
│ created_at       TEXT               │
└─────────────────────────────────────┘
```

## Processing Pipeline

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│  Search  │────▶│  Filter  │────▶│ Analyze  │────▶│  Tailor  │
│   Jobs   │     │   New    │     │   w/AI   │     │   w/AI   │
└──────────┘     └──────────┘     └──────────┘     └──────────┘
     │                │                  │                │
     │                │                  │                │
     ▼                ▼                  ▼                ▼
  JSearch        SQLite DB         Claude API        Claude API
     │                │                  │                │
     │                │                  │                │
     ▼                ▼                  ▼                ▼
 Job Data      Deduplicate       Job Analysis    Tailored Resume
     │                │                  │                │
     └────────────────┴──────────────────┴────────────────┘
                            │
                            ▼
                    ┌──────────────┐
                    │ Save Files   │
                    │ JSON + DOCX  │
                    └──────────────┘
                            │
                            ▼
                    📁 tailored_resumes/
```

## Key Features

### 🎯 Smart Matching
- Extracts key requirements from job postings
- Identifies important keywords
- Analyzes company culture and tone

### ✏️ Intelligent Editing
- Reorders experience to match job needs
- Emphasizes relevant skills
- Maintains factual accuracy
- Optimizes for ATS systems

### 📊 Tracking & Management
- Prevents duplicate job processing
- Tracks all resumes created
- Links resumes to specific jobs
- Statistics and reporting

### 🤖 Automation Ready
- Run on schedule (cron)
- Batch processing
- Configurable searches
- Email notifications (extensible)

## Customization Points

### 1. Search Criteria (config.py)
```python
SEARCHES = [
    {"query": "...", "filters": {...}},
    # Add more...
]
```

### 2. AI Prompts (resume_agent.py)
```python
def analyze_job_with_ai(self, job):
    prompt = """Your custom prompt..."""
```

### 3. DOCX Styling (resume_to_docx.py)
```python
class ResumeDocxConverter:
    # Customize fonts, colors, layout
```

### 4. Resume Structure (base_resume.json)
```json
{
  "your": "custom fields",
  "additional": "sections"
}
```

## Deployment Options

### Local
```bash
python cli.py  # Interactive
python resume_agent.py  # Batch
```

### Scheduled (Cron)
```bash
0 9 * * * cd ~/resume-agent && python resume_agent.py
```

### Cloud (GitHub Actions)
```yaml
- cron: '0 9 * * *'
  run: python resume_agent.py
```

### Docker (Future)
```dockerfile
FROM python:3.10
COPY . /app
RUN pip install -r requirements.txt
CMD ["python", "cli.py"]
```

---

**This architecture ensures:**
- ✅ No duplicate processing
- ✅ Factual accuracy maintained
- ✅ ATS optimization
- ✅ Easy customization
- ✅ Scalable design
