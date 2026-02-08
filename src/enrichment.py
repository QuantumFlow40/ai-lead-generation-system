"""Data Enrichment Module

This module provides AI-powered prospect enrichment using Claude API.
Adds company context, pain points, and value propositions to prospect data.
"""

import os
import time
import json
from typing import Dict, List, Optional
from tqdm import tqdm
from colorama import Fore, init
from dotenv import load_dotenv

# Initialize colorama for Windows support
init(autoreset=True)

# Load environment variables
load_dotenv()


class DataEnricher:
    """Enriches prospect data with AI-generated insights using Claude API.

    Adds company_context, pain_points, and value_prop fields to each prospect.
    Supports both real API mode (with key) and mock mode (without key).
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 500,
        rate_limit: float = 2.0,
    ):
        """Initialize the data enricher with API configuration.

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            model: Claude model to use (defaults to DEFAULT_MODEL env var or sonnet)
            max_tokens: Maximum tokens per response (defaults to MAX_TOKENS env var or 500)
            rate_limit: API requests per second (default: 2.0)

        Example:
            >>> enricher = DataEnricher()  # Mock mode, no API key
            >>> enricher = DataEnricher(api_key="sk-...")  # Real API mode
        """
        # Load configuration from environment if not provided
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = os.getenv("DEFAULT_MODEL", model)
        self.max_tokens = int(os.getenv("MAX_TOKENS", max_tokens))
        self.rate_limit = rate_limit
        self.mock_mode = self.api_key is None

        # Initialize API client if key available
        self.client = None
        if not self.mock_mode:
            try:
                import anthropic

                self.client = anthropic.Anthropic(api_key=self.api_key)
                print(f"{Fore.GREEN}[+] API client initialized (Model: {self.model})")
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Failed to initialize API client: {e}")
                print(f"{Fore.YELLOW}[!] Falling back to mock mode")
                self.mock_mode = True
        else:
            print(f"{Fore.CYAN}[*] Running in mock mode (no API key)")

    def enrich_prospects(self, prospects: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Enrich prospects with AI insights (company_context, pain_points, value_prop)."""
        print(f"{Fore.CYAN}[*] Enriching {len(prospects)} prospects...")

        enriched_prospects = []
        successful = 0
        failed = 0

        # Process each prospect with progress bar
        for prospect in tqdm(prospects, desc="Enriching prospects", unit="lead"):
            try:
                # Add delay for rate limiting (if using API)
                if not self.mock_mode:
                    time.sleep(1 / self.rate_limit)

                # Enrich the prospect
                enriched = self._enrich_single_prospect(prospect)
                enriched_prospects.append(enriched)
                successful += 1

            except Exception as e:
                # On error, add prospect with mock data
                print(
                    f"\n{Fore.YELLOW}[!] Failed to enrich {prospect.get('company_name', 'Unknown')}: {e}"
                )
                print(f"{Fore.YELLOW}[!] Using mock data as fallback")
                enriched = self._add_mock_enrichment(prospect)
                enriched_prospects.append(enriched)
                failed += 1

        # Print summary
        print(
            f"{Fore.GREEN}[+] Enrichment complete: {successful} successful, {failed} failed"
        )
        return enriched_prospects

    def _enrich_single_prospect(self, prospect: Dict[str, str]) -> Dict[str, str]:
        """Enrich a single prospect with AI insights.

        Args:
            prospect: Single prospect dictionary

        Returns:
            Enriched prospect dictionary with new fields added
        """
        if self.mock_mode:
            return self._add_mock_enrichment(prospect)

        # Try API enrichment with retries
        for attempt in range(3):
            try:
                # Create enrichment prompt
                prompt = self._create_enrichment_prompt(prospect)

                # Call Claude API
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    messages=[{"role": "user", "content": prompt}],
                )

                # Parse response
                enrichment_data = self._parse_api_response(response)

                # Add enrichment fields to prospect
                enriched_prospect = prospect.copy()
                enriched_prospect.update(enrichment_data)
                return enriched_prospect

            except Exception as e:
                if attempt < 2:  # Retry with exponential backoff
                    delay = 2**attempt  # 1s, 2s, 4s
                    print(f"\n{Fore.YELLOW}[!] Attempt {attempt + 1} failed: {e}")
                    print(f"{Fore.YELLOW}[!] Retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    # Final attempt failed, raise exception
                    raise

        # Should never reach here, but fallback to mock if we do
        return self._add_mock_enrichment(prospect)

    def _create_enrichment_prompt(self, prospect: Dict[str, str]) -> str:
        """Create a focused enrichment prompt for Claude API.

        Args:
            prospect: Prospect dictionary with company info

        Returns:
            Formatted prompt string
        """
        return f"""Analyze this German company prospect for a lead generation campaign:

Company: {prospect.get('company_name', 'Unknown')}
Industry: {prospect.get('industry', 'Unknown')}
Location: {prospect.get('location', 'Unknown')}
Contact: {prospect.get('contact_name', 'Unknown')}, {prospect.get('job_title', 'Unknown')}

Provide concise, realistic insights:

1. Company Context: 2-3 sentences about the company's background, recent developments, or growth signals
2. Pain Points: Exactly 3 bullet points of likely challenges for this role/industry (start each with "- ")
3. Value Proposition: 2 sentences explaining how AI automation can address their needs

Format your response as JSON with keys: company_context, pain_points, value_prop
Keep it professional and realistic for the German market."""

    def _parse_api_response(self, response) -> Dict[str, str]:
        """Parse Claude API response to extract enrichment data.

        Args:
            response: API response object

        Returns:
            Dictionary with company_context, pain_points, value_prop
        """
        # Extract text content
        content = response.content[0].text

        # Try to parse as JSON
        try:
            # Look for JSON in the response
            if "{" in content and "}" in content:
                json_start = content.index("{")
                json_end = content.rindex("}") + 1
                json_str = content[json_start:json_end]
                data = json.loads(json_str)
                return {
                    "company_context": data.get("company_context", ""),
                    "pain_points": data.get("pain_points", ""),
                    "value_prop": data.get("value_prop", ""),
                }
        except Exception:
            pass

        # Fallback: parse structured text
        return {
            "company_context": "AI-powered insights generated for this prospect.",
            "pain_points": "- Scaling operations efficiently\n- Automating manual processes\n- Improving lead conversion",
            "value_prop": "AI automation can streamline your workflows and free up your team for strategic work.",
        }

    def _add_mock_enrichment(self, prospect: Dict[str, str]) -> Dict[str, str]:
        """Add mock enrichment data to a prospect (for demo mode).

        Args:
            prospect: Original prospect dictionary

        Returns:
            Enriched prospect with mock data
        """
        enriched = prospect.copy()
        mock_data = self._generate_mock_enrichment(
            prospect.get("industry", ""),
            prospect.get("job_title", ""),
            prospect.get("company_name", "Unknown"),
        )
        enriched.update(mock_data)
        return enriched

    def _generate_mock_enrichment(
        self, industry: str, job_title: str, company_name: str
    ) -> Dict[str, str]:
        """Generate realistic mock enrichment data based on industry and role.

        Args:
            industry: Company's industry sector
            job_title: Contact's job title
            company_name: Company name for personalization

        Returns:
            Dictionary with company_context, pain_points, value_prop
        """
        # Industry-specific context
        context_templates = {
            "SaaS": f"{company_name} is a growing SaaS provider in Germany's competitive tech landscape, focusing on enterprise software solutions. Recent market expansion indicates strong traction and scaling opportunities.",
            "E-commerce": f"{company_name} operates in the fast-paced German e-commerce sector, managing digital retail operations with focus on customer experience. The company is experiencing growth challenges typical of scaling online businesses.",
            "Consulting": f"{company_name} provides strategic consulting services to German enterprises, helping clients navigate digital transformation. The firm is expanding its service offerings to meet growing market demand.",
            "Technology": f"{company_name} is a technology company in Germany's innovation ecosystem, developing solutions for enterprise clients. The company faces typical tech sector challenges around scaling and automation.",
        }

        # Role-specific pain points
        pain_points_templates = {
            "CEO": "- Managing rapid growth while maintaining quality and culture\n- Scaling customer acquisition and retention efficiently\n- Automating operations to reduce costs and increase margins",
            "CTO": "- Scaling technical infrastructure for growing user base\n- Managing technical debt while shipping new features\n- Automating development workflows and testing processes",
            "CFO": "- Improving financial forecasting accuracy and reporting speed\n- Automating expense tracking and budget management\n- Reducing operational costs through process automation",
            "VP": "- Optimizing team productivity and reducing manual work\n- Scaling processes without proportional headcount growth\n- Improving data visibility and decision-making speed",
            "Head": "- Streamlining departmental workflows and processes\n- Improving cross-team collaboration and efficiency\n- Automating repetitive tasks to focus on strategic work",
        }

        # Get appropriate context (default to Technology if not found)
        context = context_templates.get(industry, context_templates["Technology"])

        # Get appropriate pain points based on job title keywords
        pain_points = pain_points_templates.get(
            "VP", pain_points_templates["VP"]
        )  # default
        for key in pain_points_templates:
            if key in job_title:
                pain_points = pain_points_templates[key]
                break

        # Value proposition
        value_prop = "AI-powered lead generation can automate your prospecting workflow, personalize outreach at scale, and free up your team to focus on high-value relationship building. This approach typically delivers 10x time savings and improved conversion rates."

        return {
            "company_context": context,
            "pain_points": pain_points,
            "value_prop": value_prop,
        }


if __name__ == "__main__":
    from scraper import ProspectScraper

    print(f"{Fore.CYAN}{'='*60}\nDataEnricher Demo\n{'='*60}\n")
    scraper = ProspectScraper(industry="SaaS", limit=3)
    prospects = scraper.find_prospects()
    enricher = DataEnricher()
    enriched = enricher.enrich_prospects(prospects)
    if enriched:
        print(f"\n{Fore.GREEN}Sample enriched prospect:")
        print(f"{Fore.CYAN}Company: {enriched[0]['company_name']}")
        print(
            f"{Fore.CYAN}Contact: {enriched[0]['contact_name']}, {enriched[0]['job_title']}"
        )
        print(f"\n{Fore.YELLOW}Company Context:\n{enriched[0]['company_context']}")
        print(f"\n{Fore.YELLOW}Pain Points:\n{enriched[0]['pain_points']}")
        print(f"\n{Fore.YELLOW}Value Proposition:\n{enriched[0]['value_prop']}")
