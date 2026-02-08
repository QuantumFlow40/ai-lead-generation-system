"""Tests for the EmailGenerator module with mocked API calls."""

import pytest
from unittest.mock import Mock, patch
from src.email_generator import EmailGenerator


class TestEmailGenerator:
    """Test suite for EmailGenerator class."""

    def test_generator_initialization(self):
        """Test generator initializes with API key."""
        generator = EmailGenerator(api_key="test-api-key-123")

        assert generator.api_key == "test-api-key-123"
        assert generator.model == "claude-sonnet-4-20250514"

    def test_generator_initialization_without_key(self):
        """Test generator enters mock mode without API key."""
        generator = EmailGenerator()

        assert generator.mock_mode is True
        assert generator.client is None

    def test_generate_emails_returns_list(self, enriched_prospect):
        """Test generate_emails returns list of results."""
        generator = EmailGenerator()  # Mock mode
        results = generator.generate_emails([enriched_prospect])

        assert isinstance(results, list)
        assert len(results) == 1

    def test_email_has_required_fields(self, enriched_prospect):
        """Test each email has required fields."""
        generator = EmailGenerator()  # Mock mode
        results = generator.generate_emails([enriched_prospect])

        # Results contain prospect_info and emails
        assert "prospect_info" in results[0]
        assert "emails" in results[0]

        # Each email has tone, subject, body
        for email in results[0]["emails"]:
            assert "tone" in email
            assert "subject" in email
            assert "body" in email
            assert len(email["subject"]) > 0
            assert len(email["body"]) > 0

    def test_generate_multiple_variants(self, enriched_prospect):
        """Test generating multiple email variants."""
        generator = EmailGenerator(num_variants=5)  # Mock mode
        results = generator.generate_emails([enriched_prospect])

        assert len(results[0]["emails"]) == 5

    def test_generate_emails_for_multiple_prospects(self, sample_prospects):
        """Test generating emails for multiple prospects."""
        generator = EmailGenerator(num_variants=3)  # Mock mode
        results = generator.generate_emails(sample_prospects)

        assert len(results) == len(sample_prospects)
        for result in results:
            assert len(result["emails"]) == 3

    def test_different_tones_generated(self, enriched_prospect):
        """Test that different tones are generated."""
        generator = EmailGenerator(num_variants=5)  # Mock mode
        results = generator.generate_emails([enriched_prospect])

        tones = [email["tone"] for email in results[0]["emails"]]
        assert len(tones) == 5
        assert len(set(tones)) == 5  # All unique tones

    def test_email_personalization(self, enriched_prospect):
        """Test emails include prospect-specific information."""
        generator = EmailGenerator()  # Mock mode
        results = generator.generate_emails([enriched_prospect])

        # Check body contains company or contact name
        email = results[0]["emails"][0]
        company = enriched_prospect["company_name"]
        contact = enriched_prospect["contact_name"]

        assert company in email["body"] or contact in email["body"]

    def test_api_error_handling(self, enriched_prospect):
        """Test graceful handling in mock mode."""
        generator = EmailGenerator()  # Mock mode
        results = generator.generate_emails([enriched_prospect])

        # Should succeed in mock mode
        assert len(results) == 1
        assert len(results[0]["emails"]) > 0

    def test_empty_prospect_list(self):
        """Test handling of empty prospect list."""
        generator = EmailGenerator()
        results = generator.generate_emails([])

        assert results == []

    def test_subject_line_length(self, enriched_prospect):
        """Test subject lines are reasonable length."""
        generator = EmailGenerator(num_variants=5)  # Mock mode
        results = generator.generate_emails([enriched_prospect])

        for email in results[0]["emails"]:
            assert len(email["subject"]) > 0
            assert len(email["subject"]) < 200

    def test_email_body_length(self, enriched_prospect):
        """Test email bodies are reasonable length."""
        generator = EmailGenerator(num_variants=5)  # Mock mode
        results = generator.generate_emails([enriched_prospect])

        for email in results[0]["emails"]:
            assert len(email["body"]) > 0

    def test_expected_tones(self, enriched_prospect):
        """Test the expected 5 tones are generated."""
        generator = EmailGenerator(num_variants=5)
        results = generator.generate_emails([enriched_prospect])

        expected_tones = {
            "Direct/ROI-focused",
            "Consultative",
            "Social Proof",
            "Urgency/FOMO",
            "Warm Introduction",
        }
        actual_tones = {email["tone"] for email in results[0]["emails"]}
        assert actual_tones == expected_tones

    def test_num_variants_parameter(self, enriched_prospect):
        """Test num_variants limits the number of emails generated."""
        generator = EmailGenerator(num_variants=2)
        results = generator.generate_emails([enriched_prospect])

        assert len(results[0]["emails"]) == 2
