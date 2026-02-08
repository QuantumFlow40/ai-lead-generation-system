"""Email Generator Module

Generates personalized email variants in 5 distinct tones using Claude API.
Supports both real API mode and mock template mode for demos.
"""

import os
import time
import json
from typing import Dict, List, Optional, Any
from tqdm import tqdm
from colorama import Fore, init
from dotenv import load_dotenv

# Initialize colorama for Windows
init(autoreset=True)
load_dotenv()


class EmailGenerator:
    """Generates personalized prospecting emails in 5 distinct tones.

    Creates Direct/ROI, Consultative, Social Proof, Urgency/FOMO, and
    Warm Introduction email variants for each prospect.
    """

    TONES = [
        "Direct/ROI-focused",
        "Consultative",
        "Social Proof",
        "Urgency/FOMO",
        "Warm Introduction",
    ]

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 500,
        rate_limit: float = 2.0,
        num_variants: int = 5,
    ):
        """Initialize email generator with API configuration."""
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = os.getenv("DEFAULT_MODEL", model)
        self.max_tokens = int(os.getenv("MAX_TOKENS", max_tokens))
        self.rate_limit = rate_limit
        self.num_variants = min(num_variants, len(self.TONES))
        self.mock_mode = self.api_key is None

        # Initialize API client if available
        self.client = None
        if not self.mock_mode:
            try:
                import anthropic

                self.client = anthropic.Anthropic(api_key=self.api_key)
                print(
                    f"{Fore.GREEN}[+] Email generator initialized (Model: {self.model})"
                )
            except Exception as e:
                print(f"{Fore.YELLOW}[!] API init failed: {e}, using mock mode")
                self.mock_mode = True
        else:
            print(f"{Fore.CYAN}[*] Email generator in mock mode")

    def generate_emails(self, prospects: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """Generate email variants for all prospects."""
        print(
            f"{Fore.CYAN}[*] Generating {self.num_variants} email variants for {len(prospects)} prospects..."
        )

        results = []
        total_emails = 0

        for prospect in tqdm(prospects, desc="Generating emails", unit="prospect"):
            try:
                emails = self._generate_emails_for_prospect(prospect)
                results.append({"prospect_info": prospect, "emails": emails})
                total_emails += len(emails)
            except Exception as e:
                print(
                    f"\n{Fore.YELLOW}[!] Failed for {prospect.get('company_name', 'Unknown')}: {e}"
                )
                # Fallback to mock emails
                emails = self._generate_mock_emails(prospect)
                results.append({"prospect_info": prospect, "emails": emails})
                total_emails += len(emails)

        print(
            f"{Fore.GREEN}[+] Generated {total_emails} emails for {len(prospects)} prospects"
        )
        return results

    def _generate_emails_for_prospect(
        self, prospect: Dict[str, str]
    ) -> List[Dict[str, str]]:
        """Generate all email variants for a single prospect."""
        if self.mock_mode:
            return self._generate_mock_emails(prospect)

        emails = []
        for tone in self.TONES[: self.num_variants]:
            if not self.mock_mode:
                time.sleep(1 / self.rate_limit)  # Rate limiting

            try:
                email = self._generate_single_email(prospect, tone)
                emails.append(email)
            except Exception as e:
                print(f"\n{Fore.YELLOW}[!] {tone} failed, using template")
                email = self._get_mock_email_template(prospect, tone)
                emails.append(email)

        return emails

    def _generate_single_email(
        self, prospect: Dict[str, str], tone: str
    ) -> Dict[str, str]:
        """Generate a single email using Claude API with retries."""
        for attempt in range(3):
            try:
                prompt = self._create_email_prompt(prospect, tone)
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    messages=[{"role": "user", "content": prompt}],
                )
                return self._parse_email_response(response, tone)
            except Exception as e:
                if attempt < 2:
                    time.sleep(2**attempt)
                else:
                    raise

    def _create_email_prompt(self, p: Dict[str, str], tone: str) -> str:
        """Create tone-specific prompt for email generation."""
        base = f"""Write a prospecting email (100-150 words) for:
{p.get('contact_name', 'Unknown')}, {p.get('job_title', 'Unknown')} at {p.get('company_name', 'Unknown')}
Industry: {p.get('industry', 'Unknown')}, Location: {p.get('location', 'Unknown')}
Context: {p.get('company_context', 'Growing company')}
Pain Points: {p.get('pain_points', 'Scaling challenges')}

"""
        tone_instructions = {
            "Direct/ROI-focused": "Use DIRECT, ROI-FOCUSED tone. Emphasize numbers, metrics, bottom-line impact. Be confident and professional.",
            "Consultative": "Use CONSULTATIVE tone. Ask thoughtful questions, show empathy, position yourself as advisor.",
            "Social Proof": "Use SOCIAL PROOF tone. Reference case studies, similar company successes, concrete results achieved.",
            "Urgency/FOMO": "Use URGENCY/FOMO tone. Create time-sensitive framing, competitive advantage, limited opportunity.",
            "Warm Introduction": "Use WARM, PERSONAL tone. Build relationship first, informal but professional, human connection.",
        }

        return (
            base
            + tone_instructions.get(tone, "")
            + '\n\nFormat as JSON: {"subject": "...", "body": "..."}'
        )

    def _parse_email_response(self, response, tone: str) -> Dict[str, str]:
        """Parse API response to extract email subject and body."""
        content = response.content[0].text
        try:
            if "{" in content and "}" in content:
                json_start = content.index("{")
                json_end = content.rindex("}") + 1
                data = json.loads(content[json_start:json_end])
                return {
                    "tone": tone,
                    "subject": data.get("subject", "")[:60],
                    "body": data.get("body", ""),
                }
        except Exception:
            pass
        return {
            "tone": tone,
            "subject": f"Opportunity for {tone}",
            "body": content[:500],
        }

    def _generate_mock_emails(self, prospect: Dict[str, str]) -> List[Dict[str, str]]:
        """Generate all mock email templates for a prospect."""
        return [
            self._get_mock_email_template(prospect, tone)
            for tone in self.TONES[: self.num_variants]
        ]

    def _get_mock_email_template(self, p: Dict[str, str], tone: str) -> Dict[str, str]:
        """Get tone-specific mock email template."""
        name = p.get("contact_name", "there")
        company = p.get("company_name", "your company")
        industry = p.get("industry", "your industry")

        templates = {
            "Direct/ROI-focused": {
                "subject": f"10x efficiency gains at {company}",
                "body": f"Hi {name},\n\nI noticed {company}'s growth in the {industry} sector. Companies like yours typically spend 40+ hours/week on manual lead research.\n\nOur AI platform reduces this to 4 hours while improving quality:\n- 90% time savings on prospecting\n- 3x more qualified meetings\n- 50% lower customer acquisition cost\n\nWorth a quick 15-min call to see if this fits {company}'s growth plans?\n\nBest regards",
            },
            "Consultative": {
                "subject": f"Quick question about {company}'s growth strategy",
                "body": f"Hi {name},\n\nI've been following {company}'s trajectory in {industry}, and I'm curious about something.\n\nAs you scale, how are you handling the increasing complexity of lead qualification and personalized outreach? Many {industry} leaders mention this as a key bottleneck.\n\nWe've helped similar companies automate 90% of research while maintaining quality. Would love to learn about your approach and share what we're seeing in the market.\n\nOpen to a brief conversation?\n\nBest regards",
            },
            "Social Proof": {
                "subject": f"How 3 {industry} companies scaled outreach 10x",
                "body": f"Hi {name},\n\nThree {industry} companies in Germany recently achieved remarkable results:\n- Company A: Scaled from 50 to 500 qualified leads/month (same team size)\n- Company B: Reduced lead research time by 85%\n- Company C: Improved meeting conversion by 40%\n\nThe common factor? AI-powered prospecting automation.\n\nGiven {company}'s growth phase, this approach could be highly relevant. Would you be interested in a brief overview of how they did it?\n\nBest regards",
            },
            "Urgency/FOMO": {
                "subject": f"{industry} leaders are moving fast on this",
                "body": f"Hi {name},\n\nI'll be direct: 7 of the top 15 {industry} companies in Germany adopted AI-powered prospecting in Q1. The competitive gap is widening quickly.\n\nEarly movers are seeing:\n- 90% faster time-to-qualified-lead\n- 3x pipeline growth without hiring\n- Significant CAC reduction\n\nWe have 2 slots this month for implementation. Given {company}'s position in the market, wanted to see if you'd like to explore this before Q2.\n\nBest regards",
            },
            "Warm Introduction": {
                "subject": f"Impressed by {company}'s approach",
                "body": f"Hi {name},\n\nI came across {company} while researching innovative {industry} companies in Germany, and your approach really stood out.\n\nI work with teams like yours who are scaling quickly and wondering how to maintain quality while growing outreach efforts. It's a challenge I find fascinating.\n\nWould love to connect and learn more about what you're building at {company}. And if the timing's right, happy to share some ideas that might be helpful.\n\nCoffee chat sometime?\n\nCheers",
            },
        }

        template = templates.get(tone, templates["Direct/ROI-focused"])
        return {"tone": tone, "subject": template["subject"], "body": template["body"]}


if __name__ == "__main__":
    from scraper import ProspectScraper
    from enrichment import DataEnricher

    print(f"{Fore.CYAN}{'='*60}\nEmailGenerator Demo\n{'='*60}\n")

    scraper = ProspectScraper(industry="SaaS", limit=2)
    prospects = scraper.find_prospects()

    enricher = DataEnricher()
    enriched = enricher.enrich_prospects(prospects)

    generator = EmailGenerator()
    results = generator.generate_emails(enriched)

    if results:
        print(
            f"\n{Fore.GREEN}Sample emails for {results[0]['prospect_info']['contact_name']}:"
        )
        for email in results[0]["emails"]:
            print(f"\n{Fore.YELLOW}--- {email['tone']} ---")
            print(f"{Fore.CYAN}Subject: {email['subject']}")
            print(f"\n{email['body']}\n")
