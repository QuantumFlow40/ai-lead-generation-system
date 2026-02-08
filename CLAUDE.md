# Lead Gen System

AI-powered lead generation tool for prospecting, enrichment, and personalized email outreach. Portfolio project.

## Stack
- Python 3.10+
- CLI: argparse
- AI: anthropic SDK (Claude API)
- Data: pandas
- UI: colorama, tqdm
- Scraping (future): beautifulsoup4, requests
- Testing: pytest
- Formatting: black

## Commands
- Run: `python src/main.py --industry SaaS --limit 10 --enrich --generate_emails`
- Demo (no API key needed): `python demo_runner.py`
- Test: `pytest tests/ -v`
- Format: `black src/ tests/`
- Install: `pip install -r requirements.txt`

## Project Structure
```
lead-gen-system/
├── src/
│   ├── main.py              # CLI entry point, orchestrates workflow
│   ├── scraper.py           # Prospect discovery (sample data + real scraping hooks)
│   ├── enrichment.py        # AI-powered data enrichment via Claude API
│   ├── email_generator.py   # Personalized email generation (5 tone variants)
│   └── utils.py             # Helpers: CSV export, ROI calc, banner, config
├── data/                    # Input data, sample CSVs
├── output/                  # Generated outputs (gitignored)
├── demo/                    # Demo outputs
├── tests/                   # pytest test suite
├── demo_runner.py           # Full demo without API keys
├── requirements.txt
├── .env.example
└── README.md
```

## Code Style
- Google-style docstrings on all public functions
- Type hints on all function signatures
- Colored terminal output via colorama (green=success, yellow=warning, red=error, cyan=info)
- tqdm progress bars for any loop over prospects
- All API calls wrapped in try/except with retries

## Build Plan
The full step-by-step build plan is in `BUILD_PLAN.md`. To continue building this project, read that file and execute the next incomplete phase.

## Key Rules
- demo_runner.py must work WITHOUT any API keys (use mock/sample data)
- All sample data should use realistic German companies and cities
- Every module must be importable and testable independently
- Keep files under 300 lines — split if longer
