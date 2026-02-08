"""Main CLI entry point for AI Lead Generation System.

This module orchestrates the complete lead generation pipeline:
1. Prospect discovery (scraping)
2. Data enrichment (AI-powered)
3. Email generation (personalized variants)
4. Output generation and ROI reporting
"""

import argparse
import sys
import time
from typing import List, Dict, Any

from colorama import Fore, Style, init

from src.scraper import ProspectScraper
from src.enrichment import DataEnricher
from src.email_generator import EmailGenerator
from src.utils import (
    print_banner,
    save_to_csv,
    print_roi_summary,
    format_timestamp,
    load_config,
)

# Initialize colorama for cross-platform support
init(autoreset=True)


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed arguments namespace.
    """
    parser = argparse.ArgumentParser(
        description="AI-powered lead generation with enrichment and email generation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # Search parameters
    parser.add_argument(
        "--industry",
        type=str,
        default="SaaS",
        help="Target industry (default: SaaS)",
    )
    parser.add_argument(
        "--job_title",
        type=str,
        default="",
        help="Target job title (optional)",
    )
    parser.add_argument(
        "--location",
        type=str,
        default="",
        help="Target location (optional)",
    )
    parser.add_argument(
        "--company_size",
        type=str,
        default="",
        help="Target company size (optional)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Maximum number of prospects to find (default: 10)",
    )

    # Processing flags
    parser.add_argument(
        "--enrich",
        action="store_true",
        help="Enable AI-powered data enrichment",
    )
    parser.add_argument(
        "--generate_emails",
        action="store_true",
        help="Generate personalized email variants",
    )
    parser.add_argument(
        "--email_variants",
        type=int,
        default=5,
        help="Number of email variants per prospect (default: 5)",
    )

    # Output options
    parser.add_argument(
        "--output",
        type=str,
        default="",
        help="Output filepath (auto-generated if not specified)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )

    return parser.parse_args()


def print_prospect_preview(prospects: List[Dict[str, Any]], limit: int = 3) -> None:
    """Print a preview table of prospects.

    Args:
        prospects: List of prospect dictionaries.
        limit: Maximum number of prospects to preview (default 3).
    """
    print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}PROSPECT PREVIEW{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}\n")

    for i, prospect in enumerate(prospects[:limit], 1):
        print(
            f"{Fore.YELLOW}{i}. {prospect.get('company_name', 'N/A')}{Style.RESET_ALL}"
        )
        print(
            f"   Contact: {prospect.get('contact_name', 'N/A')} - {prospect.get('job_title', 'N/A')}"
        )
        print(
            f"   Industry: {prospect.get('industry', 'N/A')} | Location: {prospect.get('location', 'N/A')}"
        )
        print(f"   Email: {prospect.get('email', 'N/A')}")
        print()

    if len(prospects) > limit:
        print(f"{Fore.CYAN}... and {len(prospects) - limit} more{Style.RESET_ALL}\n")


def print_enrichment_summary(prospects: List[Dict[str, Any]], limit: int = 2) -> None:
    """Print summary of enriched data.

    Args:
        prospects: List of enriched prospect dictionaries.
        limit: Maximum number of prospects to show details for (default 2).
    """
    print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}ENRICHMENT SUMMARY{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}\n")

    for i, prospect in enumerate(prospects[:limit], 1):
        print(f"{Fore.YELLOW}{prospect.get('company_name', 'N/A')}{Style.RESET_ALL}")
        print(
            f"{Fore.GREEN}Pain Points:{Style.RESET_ALL} {prospect.get('pain_points', 'N/A')[:100]}..."
        )
        print(
            f"{Fore.GREEN}Value Prop:{Style.RESET_ALL} {prospect.get('value_prop', 'N/A')[:100]}..."
        )
        print()

    print(
        f"{Fore.GREEN}[+] Successfully enriched {len(prospects)} prospects{Style.RESET_ALL}\n"
    )


def print_email_sample(emails: List[Dict[str, Any]], limit: int = 1) -> None:
    """Print sample generated emails.

    Args:
        emails: List of email dictionaries.
        limit: Number of email samples to show (default 1).
    """
    print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}GENERATED EMAIL SAMPLE{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}\n")

    for i, email in enumerate(emails[:limit], 1):
        print(f"{Fore.YELLOW}Tone:{Style.RESET_ALL} {email.get('tone', 'N/A')}")
        print(f"{Fore.YELLOW}Subject:{Style.RESET_ALL} {email.get('subject', 'N/A')}")
        print(f"{Fore.YELLOW}Body:{Style.RESET_ALL}\n{email.get('body', 'N/A')}")
        print()

    total_emails = len(emails)
    print(
        f"{Fore.GREEN}[+] Generated {total_emails} total email variants{Style.RESET_ALL}\n"
    )


def main() -> None:
    """Main execution function for the lead generation pipeline."""
    start_time = time.time()

    # Parse arguments
    args = parse_arguments()

    # Print banner
    print_banner()

    # Load configuration
    try:
        config = load_config()
    except Exception as e:
        print(f"{Fore.RED}[!] Error loading configuration: {e}{Style.RESET_ALL}")
        sys.exit(1)

    # Step 1: Find Prospects
    print(f"{Fore.CYAN}[1/4] Finding prospects...{Style.RESET_ALL}")
    try:
        scraper = ProspectScraper(
            industry=args.industry,
            job_title=args.job_title,
            location=args.location,
            company_size=args.company_size,
            limit=args.limit,
        )
        prospects = scraper.find_prospects()

        if not prospects:
            print(
                f"{Fore.RED}[!] No prospects found. Try different search criteria.{Style.RESET_ALL}"
            )
            sys.exit(1)

        print(f"{Fore.GREEN}[+] Found {len(prospects)} prospects{Style.RESET_ALL}")
        print_prospect_preview(prospects)

    except Exception as e:
        print(f"{Fore.RED}[!] Error finding prospects: {e}{Style.RESET_ALL}")
        if args.verbose:
            raise
        sys.exit(1)

    # Step 2: Enrich Data (optional)
    if args.enrich:
        print(f"{Fore.CYAN}[2/4] Enriching prospect data with AI...{Style.RESET_ALL}")
        try:
            enricher = DataEnricher(api_key=config.get("anthropic_api_key", ""))
            prospects = enricher.enrich_prospects(prospects)
            print_enrichment_summary(prospects)

        except Exception as e:
            print(f"{Fore.YELLOW}[!] Warning: Enrichment failed: {e}{Style.RESET_ALL}")
            print(
                f"{Fore.YELLOW}    Continuing with un-enriched data...{Style.RESET_ALL}"
            )
            if args.verbose:
                raise
    else:
        print(
            f"{Fore.CYAN}[2/4] Skipping enrichment (--enrich not specified){Style.RESET_ALL}\n"
        )

    # Step 3: Generate Emails (optional)
    all_emails = []
    if args.generate_emails:
        print(f"{Fore.CYAN}[3/4] Generating personalized emails...{Style.RESET_ALL}")
        try:
            generator = EmailGenerator(
                api_key=config.get("anthropic_api_key", ""),
                num_variants=args.email_variants,
            )
            email_results = generator.generate_emails(prospects)

            # Flatten nested results for display and CSV export
            all_emails = []
            for result in email_results:
                info = result["prospect_info"]
                for email in result["emails"]:
                    flat_email = {
                        "company_name": info.get("company_name", ""),
                        "contact_name": info.get("contact_name", ""),
                        **email,
                    }
                    all_emails.append(flat_email)

            print_email_sample(all_emails)

        except Exception as e:
            print(
                f"{Fore.YELLOW}[!] Warning: Email generation failed: {e}{Style.RESET_ALL}"
            )
            print(f"{Fore.YELLOW}    Continuing without emails...{Style.RESET_ALL}")
            if args.verbose:
                raise
    else:
        print(
            f"{Fore.CYAN}[3/4] Skipping email generation (--generate_emails not specified){Style.RESET_ALL}\n"
        )

    # Step 4: Save Results
    print(f"{Fore.CYAN}[4/4] Saving results...{Style.RESET_ALL}")
    try:
        # Generate output filepath if not specified
        if not args.output:
            timestamp = format_timestamp()
            output_filepath = f"output/leads_{args.industry}_{timestamp}.csv"
        else:
            output_filepath = args.output

        # Save prospects
        save_to_csv(prospects, output_filepath)

        # Save emails if generated
        if all_emails:
            email_filepath = output_filepath.replace(".csv", "_emails.csv")
            save_to_csv(all_emails, email_filepath)

    except Exception as e:
        print(f"{Fore.RED}[!] Error saving results: {e}{Style.RESET_ALL}")
        if args.verbose:
            raise
        sys.exit(1)

    # Print ROI Summary
    print_roi_summary(len(prospects))

    # Print execution time
    elapsed_time = time.time() - start_time
    print(
        f"{Fore.CYAN}Total execution time: {elapsed_time:.2f} seconds{Style.RESET_ALL}\n"
    )

    print(f"{Fore.GREEN}{'='*80}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Pipeline completed successfully!{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{'='*80}{Style.RESET_ALL}\n")


if __name__ == "__main__":
    main()
