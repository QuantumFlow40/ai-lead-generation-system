# Quick Start Guide

Get up and running with the AI Lead Generation System in 5 minutes.

## Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- (Optional) Anthropic API key for AI features

## Installation

### Step 1: Clone and Navigate
```bash
git clone https://github.com/yourusername/lead-gen-system.git
cd lead-gen-system
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

This installs:
- `anthropic` - Claude AI SDK
- `pandas` - Data processing
- `colorama` - Colored terminal output
- `tqdm` - Progress bars
- `python-dotenv` - Environment config
- `pytest`, `black` - Development tools

### Step 3: Try the Demo
Run the demo without any configuration:
```bash
python demo_runner.py
```

You should see:
- Beautiful colored terminal output
- 10 sample prospects discovered
- AI-enriched company data (mocked)
- 50 personalized emails generated
- ROI summary showing 94% time savings

Output files created in `demo/`:
- `demo_prospects.csv`
- `demo_emails.csv`

## Using Your Own API Key

### Step 1: Get an API Key
1. Sign up at [console.anthropic.com](https://console.anthropic.com)
2. Create an API key
3. Copy the key (starts with `sk-ant-...`)

### Step 2: Configure Environment
```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your key
# ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
```

### Step 3: Run with Real AI
```bash
python -m src.main --industry SaaS --limit 5 --enrich --generate_emails
```

This will:
1. Find 5 SaaS prospects (sample data)
2. Use Claude AI to analyze each company
3. Generate 5 personalized email variants per prospect
4. Save results to `output/leads_SaaS_[timestamp].csv`

## Common Use Cases

### Use Case 1: Generate Prospect List Only
Just find prospects, no AI processing:
```bash
python -m src.main --industry E-commerce --limit 20
```

**Output:** Basic prospect data with contact info

### Use Case 2: Enrich Existing Prospects
Add AI insights to prospects:
```bash
python -m src.main --industry Technology --limit 10 --enrich
```

**Output:** Prospects + pain points + value props + company context

### Use Case 3: Full Campaign Creation
End-to-end lead gen with personalized emails:
```bash
python -m src.main \
  --industry Consulting \
  --location Munich \
  --limit 15 \
  --enrich \
  --generate_emails \
  --email_variants 5
```

**Output:**
- Enriched prospect data
- 75 personalized emails (15 × 5 variants)
- ROI metrics

### Use Case 4: Custom Output Location
Specify where to save results:
```bash
python -m src.main \
  --industry SaaS \
  --limit 10 \
  --output output/my_campaign_$(date +%Y%m%d).csv
```

## Understanding the Output

### Prospect CSV Fields
- `company_name` - Company name
- `contact_name` - Contact person
- `job_title` - Contact's role
- `industry` - Business sector
- `location` - City/region
- `email` - Contact email
- `website` - Company website
- `linkedin_company` - Company LinkedIn
- `linkedin_profile` - Contact's LinkedIn

### Enriched Fields (with `--enrich`)
- `pain_points` - Identified challenges
- `value_prop` - Tailored value proposition
- `company_context` - Recent news/context

### Email CSV Fields (with `--generate_emails`)
- `company_name` - Target company
- `contact_name` - Recipient
- `tone` - Email variant tone
- `subject` - Email subject line
- `body` - Email body content

## Command Reference

```
python -m src.main [OPTIONS]

Search Parameters:
  --industry TEXT       Target industry (SaaS, E-commerce, Technology, Consulting)
  --job_title TEXT      Filter by job title (CEO, CTO, VP of Sales, etc.)
  --location TEXT       Filter by location (Munich, Berlin, Hamburg, etc.)
  --company_size TEXT   Filter by company size
  --limit INTEGER       Max prospects to find (default: 10)

Processing Flags:
  --enrich              Enable AI enrichment
  --generate_emails     Generate personalized emails
  --email_variants INT  Email variants per prospect (default: 5)

Output:
  --output PATH         Custom output filepath
  --verbose             Show detailed logs
```

## Troubleshooting

### "Module not found" error
Make sure you run from the project root:
```bash
cd lead-gen-system
python -m src.main --help
```

### API key not working
Verify your `.env` file:
```bash
cat .env
# Should show: ANTHROPIC_API_KEY=sk-ant-...
```

### No prospects found
The current version uses sample data. Future versions will add real scraping.

### Tests failing
Run tests with Python module mode:
```bash
python -m pytest tests/ -v
```

## Next Steps

1. **Explore the code** - Start with `src/main.py` to understand the pipeline
2. **Customize prompts** - Edit `src/enrichment.py` and `src/email_generator.py`
3. **Add your data** - Replace sample data in `data/sample_input.csv`
4. **Integrate with your CRM** - Use the CSV output with your existing tools
5. **Read the docs** - Check `CLAUDE.md` and `BUILD_PLAN.md` for architecture details

## Getting Help

- **Issues**: Open an issue on GitHub
- **Questions**: Check existing issues or start a discussion
- **Contributing**: See CONTRIBUTING.md (if available)

---

You're all set! Start generating leads with AI. 🚀
