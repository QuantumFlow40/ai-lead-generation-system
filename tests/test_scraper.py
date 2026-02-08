"""Tests for the ProspectScraper module."""

import pytest
from src.scraper import ProspectScraper


class TestProspectScraper:
    """Test suite for ProspectScraper class."""

    def test_scraper_initialization(self):
        """Test scraper initializes with correct parameters."""
        scraper = ProspectScraper(
            industry="SaaS", job_title="CEO", location="Munich", limit=5
        )

        assert scraper.industry == "SaaS"
        assert scraper.job_title == "CEO"
        assert scraper.location == "Munich"
        assert scraper.limit == 5

    def test_scraper_defaults(self):
        """Test scraper uses default values when not specified."""
        scraper = ProspectScraper()

        assert scraper.industry is None
        assert scraper.job_title is None
        assert scraper.location is None
        assert scraper.limit == 10

    def test_find_prospects_returns_list(self):
        """Test find_prospects returns a list."""
        scraper = ProspectScraper(industry="SaaS", limit=5)
        prospects = scraper.find_prospects()

        assert isinstance(prospects, list)
        assert len(prospects) > 0

    def test_find_prospects_respects_limit(self):
        """Test find_prospects respects the limit parameter."""
        limit = 3
        scraper = ProspectScraper(industry="SaaS", limit=limit)
        prospects = scraper.find_prospects()

        assert len(prospects) <= limit

    def test_prospect_has_required_fields(self):
        """Test each prospect has all required fields."""
        scraper = ProspectScraper(limit=1)
        prospects = scraper.find_prospects()

        required_fields = [
            "company_name",
            "contact_name",
            "job_title",
            "location",
            "industry",
            "website",
            "linkedin_company",
            "linkedin_profile",
            "email",
        ]

        for field in required_fields:
            assert field in prospects[0]
            assert prospects[0][field] is not None

    def test_industry_filter(self):
        """Test industry filtering works correctly."""
        scraper = ProspectScraper(industry="SaaS", limit=5)
        prospects = scraper.find_prospects()

        # All prospects should match the requested industry
        for prospect in prospects:
            assert prospect["industry"] == "SaaS"

    def test_location_filter(self):
        """Test location filtering works correctly."""
        scraper = ProspectScraper(location="Munich", limit=5)
        prospects = scraper.find_prospects()

        # All prospects should match the requested location
        for prospect in prospects:
            assert prospect["location"] == "Munich"

    def test_email_format(self):
        """Test generated emails have valid format."""
        scraper = ProspectScraper(limit=3)
        prospects = scraper.find_prospects()

        for prospect in prospects:
            email = prospect["email"]
            assert "@" in email
            assert "." in email

    def test_multiple_industries(self):
        """Test scraper can handle different industries."""
        industries = ["SaaS", "E-commerce", "Technology", "Consulting"]

        for industry in industries:
            scraper = ProspectScraper(industry=industry, limit=1)
            prospects = scraper.find_prospects()

            assert len(prospects) > 0
            assert prospects[0]["industry"] == industry
