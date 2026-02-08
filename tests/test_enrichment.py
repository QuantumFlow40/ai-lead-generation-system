"""Tests for the DataEnricher module with mocked API calls."""

import pytest
from unittest.mock import Mock, patch
from src.enrichment import DataEnricher


class TestDataEnricher:
    """Test suite for DataEnricher class."""

    def test_enricher_initialization(self):
        """Test enricher initializes with API key."""
        enricher = DataEnricher(api_key="test-api-key-123")

        assert enricher.api_key == "test-api-key-123"
        assert enricher.model == "claude-sonnet-4-20250514"
        assert enricher.max_tokens == 500

    def test_enricher_initialization_without_key(self):
        """Test enricher raises error without API key."""
        with pytest.raises(ValueError, match="API key is required"):
            DataEnricher(api_key="")

    @patch("src.enrichment.Anthropic")
    def test_enrich_prospects_returns_enriched_data(
        self, mock_anthropic, sample_prospects, mock_api_response
    ):
        """Test enrich_prospects adds enrichment fields."""
        # Setup mock
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_api_response

        enricher = DataEnricher(api_key="test-key")
        enriched = enricher.enrich_prospects(sample_prospects[:1])

        assert len(enriched) == 1
        assert "pain_points" in enriched[0]
        assert "value_prop" in enriched[0]
        assert "company_context" in enriched[0]

    @patch("src.enrichment.Anthropic")
    def test_enrich_prospects_preserves_original_data(
        self, mock_anthropic, sample_prospects, mock_api_response
    ):
        """Test enrichment preserves all original prospect fields."""
        # Setup mock
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_api_response

        enricher = DataEnricher(api_key="test-key")
        original_prospect = sample_prospects[0].copy()
        enriched = enricher.enrich_prospects([original_prospect])

        # All original fields should still exist
        for key in original_prospect.keys():
            assert key in enriched[0]
            assert enriched[0][key] == original_prospect[key]

    @patch("src.enrichment.Anthropic")
    def test_enrich_multiple_prospects(
        self, mock_anthropic, sample_prospects, mock_api_response
    ):
        """Test enriching multiple prospects."""
        # Setup mock
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_api_response

        enricher = DataEnricher(api_key="test-key")
        enriched = enricher.enrich_prospects(sample_prospects)

        assert len(enriched) == len(sample_prospects)
        # API should be called once per prospect
        assert mock_client.messages.create.call_count == len(sample_prospects)

    @patch("src.enrichment.Anthropic")
    def test_api_error_handling(self, mock_anthropic, sample_prospects):
        """Test graceful handling of API errors."""
        # Setup mock to raise an exception
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.side_effect = Exception("API Error")

        enricher = DataEnricher(api_key="test-key")

        # Should not raise exception, but handle gracefully
        with pytest.raises(Exception):
            enricher.enrich_prospects(sample_prospects[:1])

    @patch("src.enrichment.Anthropic")
    def test_rate_limiting(self, mock_anthropic, sample_prospects, mock_api_response):
        """Test rate limiting is applied."""
        import time

        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_api_response

        # Set a high rate limit for testing
        enricher = DataEnricher(api_key="test-key")
        enricher.rate_limit = 10.0  # 10 requests per second

        start_time = time.time()
        enricher.enrich_prospects(sample_prospects[:2])
        elapsed = time.time() - start_time

        # Should take at least some time due to rate limiting
        assert elapsed >= 0.1  # At least 100ms for 2 requests

    @patch("src.enrichment.Anthropic")
    def test_empty_prospect_list(self, mock_anthropic):
        """Test handling of empty prospect list."""
        enricher = DataEnricher(api_key="test-key")
        enriched = enricher.enrich_prospects([])

        assert enriched == []

    @patch("src.enrichment.Anthropic")
    def test_parse_enrichment_response(
        self, mock_anthropic, sample_prospect, mock_api_response
    ):
        """Test parsing of API response into structured fields."""
        mock_client = Mock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_api_response

        enricher = DataEnricher(api_key="test-key")
        enriched = enricher.enrich_prospects([sample_prospect])

        # Check that fields are extracted correctly
        assert isinstance(enriched[0]["pain_points"], str)
        assert isinstance(enriched[0]["value_prop"], str)
        assert isinstance(enriched[0]["company_context"], str)
        assert len(enriched[0]["pain_points"]) > 0
