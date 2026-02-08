"""Main CLI entry point for AI Lead Generation System.

This module orchestrates the complete lead generation pipeline:
1. Prospect discovery (scraping)
2. Data enrichment (AI-powered)
3. Lead scoring and ranking
4. Email generation (personalized variants)
5. Multi-format export and reporting
"""

import argparse
import sys
import time
from typing import List, Dict, Any

from colorama import Fore, Style, init

from src.scraper import ProspectScraper
from src.enrichment import DataEnricher
from src.email_generator import EmailGenerator
from src.scoring import score_prospects, print_score_summary
from src.utils import (
    print_banner,
    save_to_csv,
    save_to_json,
    deduplicate_prospects,
    print_roi_summary,
    format_timestamp,
    load_config,
    generate_summary_report,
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
    parser.add_argument(
        "--score",
        action="store_true",
        help="Score and rank leads by quality (0-100)",
    )

    # Output options
    parser.add_argument(
        "--output",
        type=str,
        default="",
        help="Output filepath (auto-generated if not specified)",
    )
    parser.add_argument(
        "--format",
        type=str,
        choices=["csv", "json"],
        default="csv",
        help="Output format: csv or json (default: csv)",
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


def print_metrics_summary(metrics: Dict[str, Any]) -> None:
    """Print pipeline execution metrics.

    Args:
        metrics: Dict with step timings and operation counts.
    """
    print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}PIPELINE METRICS{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}\n")

    step_times = metrics.get("step_times", {})
    for step, duration in step_times.items():
        print(f"  {Fore.WHITE}{step}:{Style.RESET_ALL} {duration:.2f}s")

    print(f"\n  {Fore.WHITE}Prospects Found:{Style.RESET_ALL}    {metrics.get('prospects_found', 0)}")
    deduped = metrics.get("duplicates_removed", 0)
    if deduped:
        print(f"  {Fore.WHITE}Duplicates Removed:{Style.RESET_ALL} {deduped}")
    print(f"  {Fore.WHITE}Prospects Enriched:{Style.RESET_ALL} {metrics.get('enriched', 0)}")
    print(f"  {Fore.WHITE}Emails Generated:{Style.RESET_ALL}   {metrics.get('emails_generated', 0)}")
    print(f"  {Fore.WHITE}Total Time:{Style.RESET_ALL}         {metrics.get('total_time', 0):.2f}s")
    print()


def main() -> None:
    """Main execution function for the lead generation pipeline."""
    start_time = time.time()

    # Pipeline metrics
    metrics = {
        "prospects_found": 0,
        "duplicates_removed": 0,
        "enriched": 0,
        "emails_generated": 0,
        "total_time": 0,
        "step_times": {},
    }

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
    print(f"{Fore.CYAN}[1/5] Finding prospects...{Style.RESET_ALL}")
    step_start = time.time()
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

        # Deduplicate
        before_dedup = len(prospects)
        prospects = deduplicate_prospects(prospects)
        metrics["duplicates_removed"] = before_dedup - len(prospects)
        metrics["prospects_found"] = len(prospects)

        print(f"{Fore.GREEN}[+] Found {len(prospects)} prospects{Style.RESET_ALL}")
        print_prospect_preview(prospects)

    except Exception as e:
        print(f"{Fore.RED}[!] Error finding prospects: {e}{Style.RESET_ALL}")
        if args.verbose:
            raise
        sys.exit(1)
    metrics["step_times"]["Scraping"] = time.time() - step_start

    # Step 2: Enrich Data (optional)
    step_start = time.time()
    if args.enrich:
        print(f"{Fore.CYAN}[2/5] Enriching prospect data with AI...{Style.RESET_ALL}")
        try:
            enricher = DataEnricher(api_key=config.get("anthropic_api_key", ""))
            prospects = enricher.enrich_prospects(prospects)
            metrics["enriched"] = len(prospects)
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
            f"{Fore.CYAN}[2/5] Skipping enrichment (--enrich not specified){Style.RESET_ALL}\n"
        )
    metrics["step_times"]["Enrichment"] = time.time() - step_start

    # Step 3: Lead Scoring
    step_start = time.time()
    if args.score:
        print(f"{Fore.CYAN}[3/5] Scoring and ranking leads...{Style.RESET_ALL}")
        prospects = score_prospects(prospects)
        print_score_summary(prospects)
    else:
        print(
            f"{Fore.CYAN}[3/5] Skipping scoring (--score not specified){Style.RESET_ALL}\n"
        )
    metrics["step_times"]["Scoring"] = time.time() - step_start

    # Step 4: Generate Emails (optional)
    step_start = time.time()
    all_emails = []
    if args.generate_emails:
        print(f"{Fore.CYAN}[4/5] Generating personalized emails...{Style.RESET_ALL}")
        try:
            generator = EmailGenerator(
                api_key=config.get("anthropic_api_key", ""),
                num_variants=args.email_variants,
            )
            email_results = generator.generate_emails(prospects)

            # Flatten nested results for display and export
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

            metrics["emails_generated"] = len(all_emails)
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
            f"{Fore.CYAN}[4/5] Skipping email generation (--generate_emails not specified){Style.RESET_ALL}\n"
        )
    metrics["step_times"]["Email Generation"] = time.time() - step_start

    # Step 5: Save Results
    step_start = time.time()
    print(f"{Fore.CYAN}[5/5] Saving results...{Style.RESET_ALL}")
    try:
        # Generate output filepath if not specified
        timestamp = format_timestamp()
        if not args.output:
            ext = "json" if args.format == "json" else "csv"
            output_filepath = f"output/leads_{args.industry}_{timestamp}.{ext}"
        else:
            output_filepath = args.output

        # Save in chosen format
        save_fn = save_to_json if args.format == "json" else save_to_csv
        save_fn(prospects, output_filepath)

        # Save emails if generated
        if all_emails:
            ext = "json" if args.format == "json" else "csv"
            email_filepath = output_filepath.rsplit(".", 1)[0] + f"_emails.{ext}"
            save_fn(all_emails, email_filepath)

        # Generate summary report
        metrics["total_time"] = time.time() - start_time
        report_filepath = output_filepath.rsplit(".", 1)[0] + "_report.md"
        generate_summary_report(prospects, all_emails, metrics, report_filepath)

    except Exception as e:
        print(f"{Fore.RED}[!] Error saving results: {e}{Style.RESET_ALL}")
        if args.verbose:
            raise
        sys.exit(1)
    metrics["step_times"]["Export"] = time.time() - step_start

    # Print ROI Summary
    print_roi_summary(len(prospects))

    # Print Pipeline Metrics
    metrics["total_time"] = time.time() - start_time
    print_metrics_summary(metrics)

    print(f"{Fore.GREEN}{'='*80}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Pipeline completed successfully!{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{'='*80}{Style.RESET_ALL}\n")


if __name__ == "__main__":
    main()
