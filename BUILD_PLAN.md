# BUILD PLAN — Lead Gen System

This file contains the step-by-step build plan for this project.
Claude: when asked to "continue building" or "do the next phase", find the first phase marked ❌ and execute it. After completing a phase, update its status to ✅ in this file.

---

## Phase 1: Project Setup ✅

Create the full project scaffolding:

1. Create all directories: `src/`, `data/`, `output/`, `demo/`, `tests/`
2. Create `requirements.txt` with pinned versions:
   - python-dotenv, anthropic, requests, beautifulsoup4, lxml
   - pandas, tqdm, colorama
   - pytest, black, flake8 (dev)
3. Create `.env.example` with: ANTHROPIC_API_KEY, DEFAULT_MODEL=claude-sonnet-4-20250514, MAX_TOKENS=500
4. Create `.gitignore` (Python, .env, output/, venv/, IDE files, OS files)
5. Create a minimal `src/__init__.py`

**Done when:** All files exist, `pip install -r requirements.txt` works.

---

## Phase 2: Scraper Module ✅

Create `src/scraper.py` — the ProspectScraper class.

Responsibilities:
- Accept search params: industry, job_title, location, company_size, limit
- `find_prospects()` returns list of prospect dicts
- Each prospect: company_name, contact_name, job_title, location, industry, website, linkedin_company, linkedin_profile, email (generated)
- For now, generate realistic sample data (10 German companies across SaaS, e-commerce, consulting, technology sectors)
- Include clearly marked hooks (`# TODO: Replace with real scraping logic`) for BeautifulSoup/Selenium
- Add tqdm progress bar, rate limiting simulation, error handling

**Done when:** `from src.scraper import ProspectScraper` works and returns realistic data.

---

## Phase 3: Enrichment Module ✅

Create `src/enrichment.py` — AI-powered data enrichment.

Responsibilities:
- `DataEnricher` class that takes a list of prospects
- For each prospect, call Claude API to generate:
  - Recent company news/context (simulated but realistic)
  - Likely pain points for their job title + industry
  - Value proposition for AI automation services
- Use anthropic Python SDK with proper error handling
- Configurable rate limiting (default 2 req/sec)
- Exponential backoff retries (max 3)
- Return enriched prospect data with new fields: pain_points, value_prop, company_context

**Done when:** Module works with a valid API key, and gracefully errors without one.

---

## Phase 4: Email Generator Module ✅

Create `src/email_generator.py` — personalized email generation.

Responsibilities:
- `EmailGenerator` class that takes enriched prospect data
- Generate configurable number of email variants (default 5) with these tones:
  1. Direct/ROI-focused — numbers and bottom-line impact
  2. Consultative/problem-solving — ask questions, show understanding
  3. Social proof — reference case studies and results
  4. Urgency/FOMO — time-sensitive opportunity framing
  5. Warm introduction — personal, relationship-first
- Each email: subject line + body, 100-150 words
- Deep personalization using prospect's company, role, industry, pain points
- Use Claude API with carefully crafted prompts per tone
- Return structured data: list of {tone, subject, body} per prospect

**Done when:** Generates 5 distinct, high-quality email variants per prospect.

---

## Phase 5: Utilities Module ✅

Create `src/utils.py` — shared helper functions.

Include:
- `save_to_csv(data, filepath)` — save list of dicts, auto-create dirs
- `load_config()` — load from .env with defaults
- `print_banner()` — colored ASCII art banner for the tool
- `calculate_roi(num_leads, manual_minutes_per_lead=45, auto_minutes_per_lead=3)` — calculate and format time/cost savings
- `validate_email(email)` — basic regex validation
- `format_timestamp()` — for output filenames
- `generate_sample_prospects(count)` — standalone sample data generator for testing

All functions: type hints, Google docstrings.

**Done when:** All utils importable and independently testable.

---

## Phase 6: Main CLI Orchestrator ❌

Create `src/main.py` — the command-line entry point.

Arguments:
- `--industry` (str), `--job_title` (str), `--location` (str), `--company_size` (str), `--limit` (int, default 10)
- `--enrich` (flag), `--generate_emails` (flag), `--email_variants` (int, default 5)
- `--output` (filepath, optional — auto-generates if not specified)
- `--verbose` (flag)

Workflow:
1. Print banner
2. Find prospects → show count + preview table
3. If --enrich: enrich data → show enrichment summary
4. If --generate_emails: generate emails → show sample email
5. Save everything to CSV in output/
6. Print ROI metrics summary
7. Print total execution time

Use colorama throughout. Handle all errors gracefully with user-friendly messages.

**Done when:** `python src/main.py --industry SaaS --limit 5 --enrich --generate_emails` runs the full pipeline.

---

## Phase 7: Demo Runner ❌

Create `demo_runner.py` in project root.

This is the portfolio showcase script. It must:
- Work WITHOUT any API keys (all mock data)
- Run the complete pipeline with realistic fake data
- Show beautiful colored terminal output at every step
- Include mock AI responses that look realistic (pre-written enrichment + emails)
- Export results to `demo/demo_output.csv`
- Print impressive ROI summary at the end:
  - "Processed 10 prospects in X seconds"
  - "Manual time: ~7.5 hours → Automated: ~5 minutes"
  - "50 personalized emails generated"
- Should take <10 seconds to run

**Done when:** `python demo_runner.py` produces impressive, portfolio-ready terminal output.

---

## Phase 8: Sample Data ❌

Create `data/sample_input.csv` with 10 realistic German companies:

Mix of industries (SaaS, e-commerce, consulting, technology). Use real-sounding German company names and cities (Munich, Berlin, Frankfurt, Hamburg, etc.). Columns: company_name, industry, location, website, contact_name, job_title.

**Done when:** CSV exists with realistic, diverse data.

---

## Phase 9: Test Suite ❌

Create tests:
- `tests/conftest.py` — fixtures for sample data, mock API responses
- `tests/test_scraper.py` — test ProspectScraper with various params
- `tests/test_enrichment.py` — test DataEnricher with mocked API
- `tests/test_email_generator.py` — test EmailGenerator with mocked API
- `tests/test_utils.py` — test all utility functions
- `tests/test_main.py` — integration test of full pipeline with mocks

Use pytest, mock all external API calls. Aim for >80% coverage.

**Done when:** `pytest tests/ -v` passes all tests.

---

## Phase 10: README & Documentation ❌

Create a portfolio-quality `README.md`:

1. Project title + compelling tagline ("Turn cold leads into warm conversations with AI")
2. Feature highlights (4-5, with emoji bullets)
3. Quick demo GIF placeholder + how to run demo
4. Tech stack section
5. Installation (3-step: clone, install, configure)
6. Usage examples (basic, advanced, custom output)
7. Project structure tree
8. How it works (brief workflow description)
9. Performance metrics (leads/day, time savings, email quality)
10. Configuration options
11. Roadmap (v1.0 done, v2.0 planned features)
12. License (MIT)
13. Author section

Also create `docs/QUICKSTART.md` — 5-minute getting started guide.

**Done when:** README looks professional on GitHub. No broken formatting.

---

## Phase 11: Final Polish ❌

1. Run `black src/ tests/ demo_runner.py` to format all code
2. Run `flake8 src/` and fix any issues
3. Verify all imports work: `python -c "from src.scraper import ProspectScraper; from src.enrichment import DataEnricher; from src.email_generator import EmailGenerator"`
4. Run `python demo_runner.py` and verify output
5. Run `pytest tests/ -v` and verify all pass
6. Review README for typos/broken links
7. Create a `PROJECT_CHECKLIST.md` with completion status

**Done when:** Everything runs clean. Ready for `git push`.
