"""Demo Runner - Portfolio Showcase Script

This script demonstrates the full lead generation pipeline without requiring API keys.
Uses pre-written mock data to simulate AI enrichment and email generation.
Perfect for portfolio demonstrations and quick testing.
"""

import time
from typing import Dict, List, Any

from colorama import Fore, Style, init
from tqdm import tqdm

from src.utils import (
    print_banner,
    save_to_csv,
    print_roi_summary,
    generate_sample_prospects,
)

# Initialize colorama
init(autoreset=True)


# Mock enrichment data
MOCK_ENRICHMENT = {
    "SaaS": {
        "pain_points": "Struggling with manual lead qualification, slow sales cycles, and difficulty scaling outreach efforts while maintaining personalization",
        "value_prop": "AI-powered automation that qualifies leads 10x faster while generating deeply personalized outreach at scale",
        "company_context": "Recently secured Series B funding and expanding sales team across DACH region",
    },
    "E-commerce": {
        "pain_points": "High customer acquisition costs, low email engagement rates, and inability to personalize at scale across thousands of products",
        "value_prop": "Intelligent segmentation and AI-driven personalization that doubles email conversion rates while reducing manual workload by 80%",
        "company_context": "Experiencing 200% YoY growth with plans to expand into new European markets",
    },
    "Consulting": {
        "pain_points": "Inefficient prospecting process, difficulty demonstrating ROI to prospects, and consultants spending too much time on non-billable tasks",
        "value_prop": "Automated prospecting and ROI calculators that free up 15+ hours per week per consultant for billable work",
        "company_context": "Boutique firm specializing in digital transformation with blue-chip client base",
    },
    "Technology": {
        "pain_points": "Generic outreach campaigns yielding poor response rates, sales team overwhelmed with research tasks, slow pipeline growth",
        "value_prop": "AI-powered research and personalization that increases response rates by 3-5x while accelerating pipeline velocity",
        "company_context": "Fast-growing tech company with innovative product gaining traction in enterprise segment",
    },
}

# Mock email variants by tone
MOCK_EMAILS = {
    "roi_focused": {
        "subject": "Save 7.5 hours per lead - {company_name} automation opportunity",
        "body": "Hi {contact_name},\n\nI noticed {company_name} is {context_snippet}. Most companies in your position are losing 45+ minutes per lead on manual research and outreach.\n\nOur AI system reduces this to 3 minutes while improving personalization. For a team processing 100 leads/month, that's $3,750 in recovered labor costs.\n\nWorth a 15-minute conversation?\n\nBest,\n[Your Name]",
    },
    "consultative": {
        "subject": "Question about {company_name}'s outreach strategy",
        "body": "Hi {contact_name},\n\nI've been following {company_name}'s growth in the {industry} space - impressive trajectory.\n\nQuick question: How are you currently handling {pain_point}? Most {job_title}s I speak with cite this as their #1 bottleneck.\n\nI'd love to share what's working for similar companies. Open to a brief chat?\n\nBest,\n[Your Name]",
    },
    "social_proof": {
        "subject": "How [Similar Company] 3x'd their pipeline in 60 days",
        "body": "Hi {contact_name},\n\nWe recently helped a {industry} company similar to {company_name} triple their qualified pipeline while cutting research time by 85%.\n\nThe results:\n- 300% increase in qualified leads\n- 5x improvement in email response rates\n- 15 hours saved per week per rep\n\nThought this might be relevant given {context_snippet}. Worth exploring?\n\nBest,\n[Your Name]",
    },
    "urgency": {
        "subject": "Limited spots: {industry} automation pilot program",
        "body": "Hi {contact_name},\n\nWe're running a pilot program for {industry} companies looking to modernize their outreach in Q1.\n\nGiven {company_name}'s growth trajectory, I thought you might be interested. We're limiting this to 10 companies to ensure white-glove implementation.\n\n4 spots left. Interested in learning more?\n\nBest,\n[Your Name]",
    },
    "warm_intro": {
        "subject": "Thought you might find this valuable, {contact_name}",
        "body": "Hi {contact_name},\n\nI came across {company_name} and was impressed by {context_snippet}.\n\nI work with {industry} leaders facing {pain_point} - it's one of those challenges that seems unsolvable until you see the right approach.\n\nNo sales pitch, just thought I'd reach out in case you're tackling this. Happy to share what we're seeing work.\n\nBest,\n[Your Name]",
    },
}


def enrich_demo_prospects(prospects: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    """Add mock enrichment data to prospects.

    Args:
        prospects: List of basic prospect dictionaries.

    Returns:
        List of enriched prospect dictionaries.
    """
    print(f"\n{Fore.CYAN}[2/4] Enriching prospect data with AI...{Style.RESET_ALL}")

    enriched = []
    for prospect in tqdm(prospects, desc="Enriching prospects", unit="lead"):
        # Simulate API call delay
        time.sleep(0.05)

        industry = prospect.get("industry", "Technology")
        enrichment_data = MOCK_ENRICHMENT.get(industry, MOCK_ENRICHMENT["Technology"])

        enriched_prospect = prospect.copy()
        enriched_prospect.update(enrichment_data)
        enriched.append(enriched_prospect)

    print(
        f"{Fore.GREEN}[+] Successfully enriched {len(enriched)} prospects{Style.RESET_ALL}\n"
    )

    # Show sample enrichment
    sample = enriched[0]
    print(f"{Fore.YELLOW}Sample Enrichment:{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Company:{Style.RESET_ALL} {sample['company_name']}")
    print(f"{Fore.CYAN}Pain Points:{Style.RESET_ALL} {sample['pain_points'][:100]}...")
    print(f"{Fore.CYAN}Value Prop:{Style.RESET_ALL} {sample['value_prop'][:100]}...\n")

    return enriched


def generate_demo_emails(prospects: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Generate mock personalized emails for each prospect.

    Args:
        prospects: List of enriched prospect dictionaries.

    Returns:
        List of email dictionaries with tone, subject, and body.
    """
    print(f"{Fore.CYAN}[3/4] Generating personalized emails...{Style.RESET_ALL}")

    all_emails = []

    for prospect in tqdm(prospects, desc="Generating emails", unit="lead"):
        # Simulate API call delay
        time.sleep(0.05)

        for tone, template in MOCK_EMAILS.items():
            # Personalize the email
            email = {
                "company_name": prospect["company_name"],
                "contact_name": prospect["contact_name"],
                "tone": tone.replace("_", " ").title(),
                "subject": template["subject"].format(
                    company_name=prospect["company_name"],
                    contact_name=prospect["contact_name"],
                    industry=prospect.get("industry", ""),
                ),
                "body": template["body"].format(
                    contact_name=prospect["contact_name"],
                    company_name=prospect["company_name"],
                    industry=prospect.get("industry", ""),
                    job_title=prospect.get("job_title", ""),
                    context_snippet=prospect.get("company_context", "")[:80],
                    pain_point=prospect.get("pain_points", "")[:80],
                ),
            }
            all_emails.append(email)

    print(
        f"{Fore.GREEN}[+] Generated {len(all_emails)} email variants{Style.RESET_ALL}\n"
    )

    # Show sample email
    sample = all_emails[0]
    print(f"{Fore.YELLOW}Sample Email (Tone: {sample['tone']}){Style.RESET_ALL}")
    print(
        f"{Fore.CYAN}To:{Style.RESET_ALL} {sample['contact_name']} at {sample['company_name']}"
    )
    print(f"{Fore.CYAN}Subject:{Style.RESET_ALL} {sample['subject']}")
    print(f"{Fore.CYAN}Body:{Style.RESET_ALL}")
    print(f"{sample['body']}\n")

    return all_emails


def main() -> None:
    """Run the demo pipeline."""
    start_time = time.time()

    # Print banner
    print_banner()
    print(
        f"{Fore.YELLOW}DEMO MODE - Using mock data (no API keys required){Style.RESET_ALL}\n"
    )

    # Step 1: Generate sample prospects
    print(f"{Fore.CYAN}[1/4] Finding prospects...{Style.RESET_ALL}")
    prospects = generate_sample_prospects(count=10)
    print(f"{Fore.GREEN}[+] Found {len(prospects)} prospects{Style.RESET_ALL}")

    # Show preview
    print(f"\n{Fore.CYAN}Preview:{Style.RESET_ALL}")
    for i, p in enumerate(prospects[:3], 1):
        print(f"  {i}. {p['company_name']} - {p['contact_name']} ({p['job_title']})")
    print(f"  ... and {len(prospects) - 3} more\n")

    # Step 2: Enrich prospects
    prospects = enrich_demo_prospects(prospects)

    # Step 3: Generate emails
    emails = generate_demo_emails(prospects)

    # Step 4: Save results
    print(f"{Fore.CYAN}[4/4] Saving results...{Style.RESET_ALL}")
    save_to_csv(prospects, "demo/demo_prospects.csv")
    save_to_csv(emails, "demo/demo_emails.csv")
    print()

    # Print ROI summary
    print_roi_summary(len(prospects))

    # Print final stats
    elapsed = time.time() - start_time
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}DEMO COMPLETE{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
    print(
        f"{Fore.GREEN}Processed:{Style.RESET_ALL} {len(prospects)} prospects in {elapsed:.2f} seconds"
    )
    print(f"{Fore.GREEN}Generated:{Style.RESET_ALL} {len(emails)} personalized emails")
    print(
        f"{Fore.GREEN}Avg time per prospect:{Style.RESET_ALL} {elapsed/len(prospects):.2f}s"
    )
    print(
        f"{Fore.GREEN}Time savings:{Style.RESET_ALL} ~7 hours of manual work automated"
    )
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}\n")

    print(f"{Fore.YELLOW}Output files saved to:{Style.RESET_ALL}")
    print(f"  - demo/demo_prospects.csv")
    print(f"  - demo/demo_emails.csv\n")


if __name__ == "__main__":
    main()
