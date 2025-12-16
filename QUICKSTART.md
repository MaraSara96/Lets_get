# 🚀 QUICK START GUIDE

## 5-Minute Setup

### Step 1: Install Dependencies (30 seconds)
```bash
cd resume-agent
pip install -r requirements.txt
```

### Step 2: Get API Keys (2 minutes)

**RapidAPI (JSearch):**
1. Go to: https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
2. Click "Subscribe to Test"
3. Choose free tier (100 requests/month)
4. Copy your API key

**Anthropic API:**
1. Go to: https://console.anthropic.com
2. Sign up/login
3. Click "Get API Keys"
4. Create new key
5. Copy your API key

### Step 3: Set Environment Variables (10 seconds)
```bash
export RAPIDAPI_KEY="your_rapidapi_key_here"
export ANTHROPIC_API_KEY="your_anthropic_api_key_here"
```

**Or create `.env` file:**
```bash
echo 'RAPIDAPI_KEY="your_key_here"' > .env
echo 'ANTHROPIC_API_KEY="your_key_here"' >> .env
source .env
```

### Step 4: Run the CLI (1 minute)
```bash
python cli.py
```

Choose option 4 to create your base resume, then option 1 to search for jobs!

## Test Run (Without Real Keys)

Want to see the code structure first?
```bash
python resume_agent.py --help
```

## What Happens Next?

1. Agent searches job boards
2. Finds new job postings matching your criteria
3. Analyzes each job with AI
4. Tailors your resume automatically
5. Saves both JSON and DOCX formats
6. Tracks everything in database

## Output Files

Check `tailored_resumes/` folder:
```
tailored_resumes/
├── Google_Software_Engineer_20231215_120000.json
├── Google_Software_Engineer_20231215_120000.docx
├── Meta_Backend_Developer_20231215_120100.json
└── Meta_Backend_Developer_20231215_120100.docx
```

## Example Job Search

```python
python cli.py

> 1 (Search for jobs)
> Query: "python developer remote"
> Date posted: week
> Remote only: yes
> Employment type: FULLTIME

# Agent will:
# - Find ~10-20 remote Python jobs
# - Analyze requirements with AI
# - Tailor your resume for each
# - Create downloadable DOCX files
```

## Common Commands

```bash
# Run interactive CLI
python cli.py

# Run with config file
python resume_agent.py

# Convert resume to DOCX
python resume_to_docx.py tailored_resumes/resume.json

# Example usage
python example_usage.py
```

## Tips for Best Results

1. **Good Base Resume**: Include detailed achievements, not just job duties
2. **Specific Searches**: "python developer in NYC" better than just "developer"
3. **Review Output**: Always review before submitting
4. **Update Regularly**: Keep your base resume current

## Troubleshooting

**"No jobs found"**
- Try broader search terms
- Change date filter (week → month)
- Check if remote_only is too restrictive

**"API Error"**
- Verify API keys are set
- Check API subscription is active
- Try again in a few minutes (rate limits)

**"Resume template created"**
- This is normal on first run
- Edit `base_resume.json` with your real info
- Run again after updating

## Next Steps

1. ✅ Set up API keys
2. ✅ Create your base resume
3. ✅ Run first job search
4. 📝 Review generated resumes
5. 🎨 Customize prompts (optional)
6. 🤖 Automate with cron (optional)

## Need Help?

- Read full `README.md` for detailed docs
- Check `example_usage.py` for code examples
- Review `config.py` for all options

---

**You're ready! Run `python cli.py` to start! 🚀**
