"""Utility functions for lead generation system.

This module provides shared helper functions for:
- CSV I/O operations
- Configuration loading
- Terminal UI elements
- ROI calculations
- Email validation
- Timestamp formatting
- Sample data generation
"""

import csv
import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from colorama import Fore, Style, init
from dotenv import load_dotenv

# Initialize colorama for cross-platform colored output
init(autoreset=True)


def save_to_csv(data: List[Dict[str, Any]], filepath: str) -> None:
    """Save list of dictionaries to CSV file, creating directories if needed.

    Args:
        data: List of dictionaries with consistent keys.
        filepath: Path to output CSV file.

    Raises:
        ValueError: If data is empty or has no keys.
        IOError: If file cannot be written.
    """
    if not data:
        raise ValueError("Cannot save empty data to CSV")

    # Create parent directories if they don't exist
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)

    # Write CSV
    fieldnames = data[0].keys()
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    print(f"{Fore.GREEN}[+] Saved {len(data)} records to {filepath}{Style.RESET_ALL}")


def save_to_json(data: List[Dict[str, Any]], filepath: str) -> None:
    """Save list of dictionaries to JSON file, creating directories if needed.

    Args:
        data: List of dictionaries to serialize.
        filepath: Path to output JSON file.

    Raises:
        ValueError: If data is empty.
    """
    if not data:
        raise ValueError("Cannot save empty data to JSON")

    Path(filepath).parent.mkdir(parents=True, exist_ok=True)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"{Fore.GREEN}[+] Saved {len(data)} records to {filepath}{Style.RESET_ALL}")


def deduplicate_prospects(
    prospects: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Remove duplicate prospects based on company_name + contact_name.

    Args:
        prospects: List of prospect dictionaries.

    Returns:
        Deduplicated list preserving first occurrence order.
    """
    seen = set()
    unique = []
    duplicates = 0
    for p in prospects:
        key = (
            p.get("company_name", "").lower().strip(),
            p.get("contact_name", "").lower().strip(),
        )
        if key not in seen:
            seen.add(key)
            unique.append(p)
        else:
            duplicates += 1

    if duplicates:
        print(
            f"{Fore.YELLOW}[*] Removed {duplicates} duplicate prospect(s){Style.RESET_ALL}"
        )

    return unique


def load_config() -> Dict[str, str]:
    """Load configuration from .env file with sensible defaults.

    Returns:
        Dictionary of configuration values.
    """
    load_dotenv()

    config = {
        "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY", ""),
        "default_model": os.getenv("DEFAULT_MODEL", "claude-sonnet-4-20250514"),
        "max_tokens": int(os.getenv("MAX_TOKENS", "500")),
        "rate_limit": float(os.getenv("RATE_LIMIT", "2.0")),
    }

    return config


def print_banner() -> None:
    """Print colored ASCII art banner for the lead generation tool."""
    banner = """
    ==============================================================

              AI Lead Generation System

         Turn cold leads into warm conversations with AI

    ==============================================================
    """
    print(f"{Fore.CYAN}{banner}{Style.RESET_ALL}")


def calculate_roi(
    num_leads: int,
    manual_minutes_per_lead: int = 45,
    auto_minutes_per_lead: int = 3,
) -> Dict[str, Any]:
    """Calculate time and cost savings from automation.

    Args:
        num_leads: Number of leads processed.
        manual_minutes_per_lead: Minutes to process one lead manually (default 45).
        auto_minutes_per_lead: Minutes to process one lead with automation (default 3).

    Returns:
        Dictionary with ROI metrics:
            - manual_hours: Total manual processing time in hours
            - auto_hours: Total automated processing time in hours
            - time_saved_hours: Hours saved
            - time_saved_percent: Percentage of time saved
            - cost_saved: Estimated cost saved (at $50/hour)
    """
    manual_minutes = num_leads * manual_minutes_per_lead
    auto_minutes = num_leads * auto_minutes_per_lead

    manual_hours = manual_minutes / 60
    auto_hours = auto_minutes / 60
    time_saved_hours = manual_hours - auto_hours
    time_saved_percent = (
        (time_saved_hours / manual_hours * 100) if manual_hours > 0 else 0
    )

    # Assume $50/hour labor cost
    cost_saved = time_saved_hours * 50

    return {
        "manual_hours": round(manual_hours, 2),
        "auto_hours": round(auto_hours, 2),
        "time_saved_hours": round(time_saved_hours, 2),
        "time_saved_percent": round(time_saved_percent, 1),
        "cost_saved": round(cost_saved, 2),
    }


def print_roi_summary(num_leads: int) -> None:
    """Print formatted ROI summary to terminal.

    Args:
        num_leads: Number of leads processed.
    """
    roi = calculate_roi(num_leads)

    print(f"\n{Fore.YELLOW}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}ROI SUMMARY{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Leads Processed:{Style.RESET_ALL} {num_leads}")
    print(f"{Fore.CYAN}Manual Time:{Style.RESET_ALL} ~{roi['manual_hours']} hours")
    print(f"{Fore.CYAN}Automated Time:{Style.RESET_ALL} ~{roi['auto_hours']} hours")
    print(
        f"{Fore.GREEN}Time Saved:{Style.RESET_ALL} {roi['time_saved_hours']} hours ({roi['time_saved_percent']}%)"
    )
    print(f"{Fore.GREEN}Cost Saved:{Style.RESET_ALL} ${roi['cost_saved']}")
    print(f"{Fore.YELLOW}{'='*60}{Style.RESET_ALL}\n")


def validate_email(email: str) -> bool:
    """Validate email address using regex pattern.

    Args:
        email: Email address string to validate.

    Returns:
        True if email format is valid, False otherwise.
    """
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def format_timestamp(include_time: bool = True) -> str:
    """Generate formatted timestamp for output filenames.

    Args:
        include_time: If True, includes time component (default True).

    Returns:
        Formatted timestamp string.
        Examples: "2025-01-15_14-30-45" or "2025-01-15"
    """
    if include_time:
        return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return datetime.now().strftime("%Y-%m-%d")


def generate_sample_prospects(count: int = 10) -> List[Dict[str, str]]:
    """Generate realistic sample prospect data for testing.

    Creates sample data with German companies across various industries.

    Args:
        count: Number of sample prospects to generate (default 10).

    Returns:
        List of prospect dictionaries with all standard fields.
    """
    sample_companies = [
        {
            "company_name": "TechVision GmbH",
            "industry": "SaaS",
            "location": "Munich",
            "website": "www.techvision.de",
            "contact_name": "Anna Schmidt",
            "job_title": "Head of Sales",
            "linkedin_company": "https://linkedin.com/company/techvision-gmbh",
            "linkedin_profile": "https://linkedin.com/in/anna-schmidt-tech",
            "email": "a.schmidt@techvision.de",
        },
        {
            "company_name": "DataFlow Solutions",
            "industry": "SaaS",
            "location": "Berlin",
            "website": "www.dataflow-solutions.com",
            "contact_name": "Markus Weber",
            "job_title": "VP of Marketing",
            "linkedin_company": "https://linkedin.com/company/dataflow-solutions",
            "linkedin_profile": "https://linkedin.com/in/markus-weber",
            "email": "m.weber@dataflow-solutions.com",
        },
        {
            "company_name": "CloudBridge AG",
            "industry": "Technology",
            "location": "Frankfurt",
            "website": "www.cloudbridge.de",
            "contact_name": "Julia Becker",
            "job_title": "CTO",
            "linkedin_company": "https://linkedin.com/company/cloudbridge-ag",
            "linkedin_profile": "https://linkedin.com/in/julia-becker-cto",
            "email": "j.becker@cloudbridge.de",
        },
        {
            "company_name": "EcomPro Deutschland",
            "industry": "E-commerce",
            "location": "Hamburg",
            "website": "www.ecompro.de",
            "contact_name": "Thomas Meyer",
            "job_title": "Director of Operations",
            "linkedin_company": "https://linkedin.com/company/ecompro-deutschland",
            "linkedin_profile": "https://linkedin.com/in/thomas-meyer-ops",
            "email": "t.meyer@ecompro.de",
        },
        {
            "company_name": "Innovate Consulting",
            "industry": "Consulting",
            "location": "Cologne",
            "website": "www.innovate-consulting.com",
            "contact_name": "Sarah Fischer",
            "job_title": "Managing Partner",
            "linkedin_company": "https://linkedin.com/company/innovate-consulting",
            "linkedin_profile": "https://linkedin.com/in/sarah-fischer-partner",
            "email": "s.fischer@innovate-consulting.com",
        },
        {
            "company_name": "AutomateNow GmbH",
            "industry": "SaaS",
            "location": "Stuttgart",
            "website": "www.automatenow.de",
            "contact_name": "Michael Hoffmann",
            "job_title": "CEO",
            "linkedin_company": "https://linkedin.com/company/automatenow",
            "linkedin_profile": "https://linkedin.com/in/michael-hoffmann-ceo",
            "email": "m.hoffmann@automatenow.de",
        },
        {
            "company_name": "DigitalFirst Media",
            "industry": "Technology",
            "location": "Düsseldorf",
            "website": "www.digitalfirst-media.com",
            "contact_name": "Laura Schneider",
            "job_title": "Head of Growth",
            "linkedin_company": "https://linkedin.com/company/digitalfirst-media",
            "linkedin_profile": "https://linkedin.com/in/laura-schneider-growth",
            "email": "l.schneider@digitalfirst-media.com",
        },
        {
            "company_name": "SmartRetail Systems",
            "industry": "E-commerce",
            "location": "Leipzig",
            "website": "www.smartretail.de",
            "contact_name": "David Wagner",
            "job_title": "VP of Product",
            "linkedin_company": "https://linkedin.com/company/smartretail-systems",
            "linkedin_profile": "https://linkedin.com/in/david-wagner-product",
            "email": "d.wagner@smartretail.de",
        },
        {
            "company_name": "ProcessPro Advisors",
            "industry": "Consulting",
            "location": "Nuremberg",
            "website": "www.processpro-advisors.com",
            "contact_name": "Elena Richter",
            "job_title": "Senior Consultant",
            "linkedin_company": "https://linkedin.com/company/processpro-advisors",
            "linkedin_profile": "https://linkedin.com/in/elena-richter-consultant",
            "email": "e.richter@processpro-advisors.com",
        },
        {
            "company_name": "NextGen Analytics",
            "industry": "SaaS",
            "location": "Dresden",
            "website": "www.nextgen-analytics.de",
            "contact_name": "Sebastian Klein",
            "job_title": "Head of Customer Success",
            "linkedin_company": "https://linkedin.com/company/nextgen-analytics",
            "linkedin_profile": "https://linkedin.com/in/sebastian-klein-success",
            "email": "s.klein@nextgen-analytics.de",
        },
    ]

    # Return requested number of prospects, cycling through if count > 10
    result = []
    for i in range(count):
        result.append(sample_companies[i % len(sample_companies)].copy())

    return result


def generate_summary_report(
    prospects: List[Dict[str, Any]],
    emails: List[Dict[str, Any]],
    metrics: Dict[str, Any],
    filepath: str,
) -> None:
    """Generate a Markdown summary report of the pipeline run.

    Args:
        prospects: Final list of scored/enriched prospects.
        emails: Flat list of generated emails.
        metrics: Pipeline metrics dict with step timings and counts.
        filepath: Path for the .md output file.
    """
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# Lead Generation Report",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## Pipeline Summary",
        "",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Prospects Found | {metrics.get('prospects_found', 0)} |",
        f"| Duplicates Removed | {metrics.get('duplicates_removed', 0)} |",
        f"| Prospects Enriched | {metrics.get('enriched', 0)} |",
        f"| Emails Generated | {metrics.get('emails_generated', 0)} |",
        f"| Total Time | {metrics.get('total_time', 0):.1f}s |",
        "",
    ]

    # Scoring breakdown
    scored = [p for p in prospects if "lead_score" in p]
    if scored:
        hot = sum(1 for p in scored if p.get("lead_tier") == "Hot")
        warm = sum(1 for p in scored if p.get("lead_tier") == "Warm")
        cold = sum(1 for p in scored if p.get("lead_tier") == "Cold")
        avg = sum(p["lead_score"] for p in scored) / len(scored)
        lines += [
            "## Lead Scoring",
            "",
            f"| Tier | Count |",
            f"|------|-------|",
            f"| Hot (80+) | {hot} |",
            f"| Warm (55-79) | {warm} |",
            f"| Cold (<55) | {cold} |",
            f"| **Average Score** | **{avg:.0f}/100** |",
            "",
        ]

    # Top prospects
    if scored:
        lines += ["## Top Prospects", ""]
        for i, p in enumerate(scored[:5], 1):
            lines.append(
                f"{i}. **{p.get('company_name', 'N/A')}** "
                f"({p.get('contact_name', 'N/A')}, {p.get('job_title', 'N/A')}) "
                f"- Score: {p['lead_score']}/100 [{p['lead_tier']}]"
            )
        lines.append("")

    # Step timings
    step_times = metrics.get("step_times", {})
    if step_times:
        lines += ["## Step Timings", "", "| Step | Duration |", "|------|----------|"]
        for step, duration in step_times.items():
            lines.append(f"| {step} | {duration:.2f}s |")
        lines.append("")

    lines += [
        "---",
        "*Generated by AI Lead Generation System*",
    ]

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"{Fore.GREEN}[+] Summary report saved to {filepath}{Style.RESET_ALL}")
