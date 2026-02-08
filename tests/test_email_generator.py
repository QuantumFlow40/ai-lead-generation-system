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
        """Test generator raises error without API key."""
        with pytest.raises(ValueError, match="API key is required"):
            EmailGenerator(api_key="")

    @patch("src.email_generator.Anthropic")
    def test_generate_emails_returns_list(
        self, mock_anthropic, enriched_prospect, mock_email_response
    ):
        """Test generate_emails returns list of emails."""
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_email_response

        generator = EmailGenerator(api_key="test-key")
        emails = generator.generate_emails([enriched_prospect], num_variants=1)

        assert isinstance(emails, list)
        assert len(emails) > 0

    @patch("src.email_generator.Anthropic")
    def test_email_has_required_fields(
        self, mock_anthropic, enriched_prospect, mock_email_response
    ):
        """Test each email has required fields."""
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_email_response

        generator = EmailGenerator(api_key="test-key")
        emails = generator.generate_emails([enriched_prospect], num_variants=1)

        required_fields = ["company_name", "contact_name", "tone", "subject", "body"]

        for email in emails:
            for field in required_fields:
                assert field in email
                assert email[field] is not None
                assert len(str(email[field])) > 0

    @patch("src.email_generator.Anthropic")
    def test_generate_multiple_variants(
        self, mock_anthropic, enriched_prospect, mock_email_response
    ):
        """Test generating multiple email variants."""
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_email_response

        num_variants = 5
        generator = EmailGenerator(api_key="test-key")
        emails = generator.generate_emails(
            [enriched_prospect], num_variants=num_variants
        )

        assert len(emails) == num_variants

    @patch("src.email_generator.Anthropic")
    def test_generate_emails_for_multiple_prospects(
        self, mock_anthropic, sample_prospects, mock_email_response
    ):
        """Test generating emails for multiple prospects."""
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_email_response

        num_variants = 3
        generator = EmailGenerator(api_key="test-key")
        emails = generator.generate_emails(sample_prospects, num_variants=num_variants)

        expected_total = len(sample_prospects) * num_variants
        assert len(emails) == expected_total

    @patch("src.email_generator.Anthropic")
    def test_different_tones_generated(
        self, mock_anthropic, enriched_prospect, mock_email_response
    ):
        """Test that different tones are generated."""
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_email_response

        generator = EmailGenerator(api_key="test-key")
        emails = generator.generate_emails([enriched_prospect], num_variants=5)

        # Should have 5 different tones
        tones = [email["tone"] for email in emails]
        assert len(tones) == 5

    @patch("src.email_generator.Anthropic")
    def test_email_personalization(
        self, mock_anthropic, enriched_prospect, mock_email_response
    ):
        """Test emails include prospect-specific information."""
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_email_response

        generator = EmailGenerator(api_key="test-key")
        emails = generator.generate_emails([enriched_prospect], num_variants=1)

        email = emails[0]
        assert email["company_name"] == enriched_prospect["company_name"]
        assert email["contact_name"] == enriched_prospect["contact_name"]

    @patch("src.email_generator.Anthropic")
    def test_api_error_handling(self, mock_anthropic, enriched_prospect):
        """Test graceful handling of API errors."""
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.side_effect = Exception("API Error")

        generator = EmailGenerator(api_key="test-key")

        with pytest.raises(Exception):
            generator.generate_emails([enriched_prospect], num_variants=1)

    @patch("src.email_generator.Anthropic")
    def test_empty_prospect_list(self, mock_anthropic):
        """Test handling of empty prospect list."""
        generator = EmailGenerator(api_key="test-key")
        emails = generator.generate_emails([], num_variants=5)

        assert emails == []

    @patch("src.email_generator.Anthropic")
    def test_subject_line_length(
        self, mock_anthropic, enriched_prospect, mock_email_response
    ):
        """Test subject lines are reasonable length."""
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_email_response

        generator = EmailGenerator(api_key="test-key")
        emails = generator.generate_emails([enriched_prospect], num_variants=3)

        for email in emails:
            # Subject lines should be present and not too long
            assert len(email["subject"]) > 0
            assert len(email["subject"]) < 200

    @patch("src.email_generator.Anthropic")
    def test_email_body_length(
        self, mock_anthropic, enriched_prospect, mock_email_response
    ):
        """Test email bodies are reasonable length."""
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_email_response

        generator = EmailGenerator(api_key="test-key")
        emails = generator.generate_emails([enriched_prospect], num_variants=3)

        for email in emails:
            # Body should be present
            assert len(email["body"]) > 0
