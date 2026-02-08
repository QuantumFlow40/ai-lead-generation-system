"""Lead Scoring Module

Scores prospects 0-100 based on data completeness, role seniority,
enrichment quality, and contact information. Assigns Hot/Warm/Cold tiers.
"""

from typing import Any, Dict, List, Tuple

from colorama import Fore, Style, init

init(autoreset=True)

# Seniority tiers for job title scoring
SENIORITY_SCORES = {
    "CEO": 30,
    "CTO": 30,
    "CFO": 30,
    "COO": 30,
    "Founder": 30,
    "Managing Partner": 28,
    "VP": 25,
    "Director": 22,
    "Head": 20,
    "Senior": 15,
    "Manager": 12,
    "Lead": 10,
}

# Required base fields for completeness scoring
REQUIRED_FIELDS = [
    "company_name",
    "contact_name",
    "job_title",
    "industry",
    "location",
    "email",
]

# Optional enrichment fields that add value
ENRICHMENT_FIELDS = ["company_context", "pain_points", "value_prop"]


def score_prospect(prospect: Dict[str, Any]) -> Dict[str, Any]:
    """Score a single prospect on a 0-100 scale.

    Scoring breakdown:
        - Data completeness (0-30): All required fields filled
        - Role seniority (0-30): C-suite > VP > Head > Manager
        - Enrichment quality (0-25): Has AI-generated insights
        - Contact quality (0-15): Valid email + LinkedIn profile

    Args:
        prospect: Prospect dictionary with standard fields.

    Returns:
        Prospect dict with added 'lead_score' and 'lead_tier' fields.
    """
    score = 0

    # 1. Data completeness (0-30 points)
    filled = sum(1 for f in REQUIRED_FIELDS if prospect.get(f))
    score += int((filled / len(REQUIRED_FIELDS)) * 30)

    # 2. Role seniority (0-30 points)
    job_title = prospect.get("job_title", "")
    seniority_score = 5  # baseline
    for title_keyword, points in SENIORITY_SCORES.items():
        if title_keyword.lower() in job_title.lower():
            seniority_score = points
            break
    score += seniority_score

    # 3. Enrichment quality (0-25 points)
    enriched_count = sum(
        1 for f in ENRICHMENT_FIELDS
        if prospect.get(f) and len(str(prospect[f])) > 10
    )
    score += int((enriched_count / len(ENRICHMENT_FIELDS)) * 25)

    # 4. Contact quality (0-15 points)
    if prospect.get("email") and "@" in str(prospect.get("email", "")):
        score += 8
    if prospect.get("linkedin_profile"):
        score += 4
    if prospect.get("website"):
        score += 3

    # Assign tier
    if score >= 80:
        tier = "Hot"
    elif score >= 55:
        tier = "Warm"
    else:
        tier = "Cold"

    scored = prospect.copy()
    scored["lead_score"] = min(score, 100)
    scored["lead_tier"] = tier
    return scored


def score_prospects(prospects: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Score and rank a list of prospects.

    Args:
        prospects: List of prospect dictionaries.

    Returns:
        Scored prospects sorted by lead_score descending.
    """
    scored = [score_prospect(p) for p in prospects]
    scored.sort(key=lambda p: p["lead_score"], reverse=True)
    return scored


def get_score_distribution(prospects: List[Dict[str, Any]]) -> Dict[str, int]:
    """Get count of prospects per tier.

    Args:
        prospects: List of scored prospect dictionaries.

    Returns:
        Dict with tier counts: {"Hot": n, "Warm": n, "Cold": n}.
    """
    dist = {"Hot": 0, "Warm": 0, "Cold": 0}
    for p in prospects:
        tier = p.get("lead_tier", "Cold")
        dist[tier] = dist.get(tier, 0) + 1
    return dist


def print_score_summary(prospects: List[Dict[str, Any]]) -> None:
    """Print a formatted scoring summary to terminal.

    Args:
        prospects: List of scored prospect dictionaries.
    """
    if not prospects:
        return

    dist = get_score_distribution(prospects)
    scores = [p.get("lead_score", 0) for p in prospects]
    avg_score = sum(scores) / len(scores)

    print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}LEAD SCORING SUMMARY{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}\n")

    print(f"  {Fore.WHITE}Average Score:{Style.RESET_ALL}  {avg_score:.0f}/100")
    print(f"  {Fore.RED}Hot (80+):{Style.RESET_ALL}       {dist['Hot']} prospects")
    print(f"  {Fore.YELLOW}Warm (55-79):{Style.RESET_ALL}   {dist['Warm']} prospects")
    print(f"  {Fore.BLUE}Cold (<55):{Style.RESET_ALL}      {dist['Cold']} prospects\n")

    # Show top 3 prospects
    print(f"  {Fore.WHITE}Top Prospects:{Style.RESET_ALL}")
    for i, p in enumerate(prospects[:3], 1):
        tier_color = (
            Fore.RED if p["lead_tier"] == "Hot"
            else Fore.YELLOW if p["lead_tier"] == "Warm"
            else Fore.BLUE
        )
        print(
            f"    {i}. {p.get('company_name', 'N/A')} "
            f"({p.get('contact_name', 'N/A')}) - "
            f"{tier_color}{p['lead_score']}/100 [{p['lead_tier']}]{Style.RESET_ALL}"
        )

    print()
