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
        """Test enricher enters mock mode without API key."""
        enricher = DataEnricher()

        assert enricher.mock_mode is True
        assert enricher.client is None

    def test_enricher_mock_mode_with_empty_string(self):
        """Test enricher enters mock mode with empty string key."""
        enricher = DataEnricher(api_key="")

        # Empty string is falsy, so falls back to env var (None) -> mock mode
        assert enricher.mock_mode is True

    def test_enrich_prospects_returns_enriched_data(self, sample_prospects):
        """Test enrich_prospects adds enrichment fields in mock mode."""
        enricher = DataEnricher()  # Mock mode
        enriched = enricher.enrich_prospects(sample_prospects[:1])

        assert len(enriched) == 1
        assert "pain_points" in enriched[0]
        assert "value_prop" in enriched[0]
        assert "company_context" in enriched[0]

    def test_enrich_prospects_preserves_original_data(self, sample_prospects):
        """Test enrichment preserves all original prospect fields."""
        enricher = DataEnricher()  # Mock mode
        original_prospect = sample_prospects[0].copy()
        enriched = enricher.enrich_prospects([original_prospect])

        # All original fields should still exist
        for key in sample_prospects[0].keys():
            assert key in enriched[0]
            assert enriched[0][key] == sample_prospects[0][key]

    def test_enrich_multiple_prospects(self, sample_prospects):
        """Test enriching multiple prospects."""
        enricher = DataEnricher()  # Mock mode
        enriched = enricher.enrich_prospects(sample_prospects)

        assert len(enriched) == len(sample_prospects)
        for prospect in enriched:
            assert "pain_points" in prospect
            assert "value_prop" in prospect
            assert "company_context" in prospect

    def test_api_error_handling(self, sample_prospects):
        """Test graceful handling when enrichment falls back to mock."""
        enricher = DataEnricher()  # Mock mode
        # Should not raise exception in mock mode
        enriched = enricher.enrich_prospects(sample_prospects[:1])

        assert len(enriched) == 1
        assert "pain_points" in enriched[0]

    def test_rate_limiting_config(self):
        """Test rate limiting configuration."""
        enricher = DataEnricher(rate_limit=5.0)
        assert enricher.rate_limit == 5.0

    def test_empty_prospect_list(self):
        """Test handling of empty prospect list."""
        enricher = DataEnricher()
        enriched = enricher.enrich_prospects([])

        assert enriched == []

    def test_enrichment_fields_are_strings(self, sample_prospect):
        """Test enrichment fields are non-empty strings."""
        enricher = DataEnricher()  # Mock mode
        enriched = enricher.enrich_prospects([sample_prospect])

        assert isinstance(enriched[0]["pain_points"], str)
        assert isinstance(enriched[0]["value_prop"], str)
        assert isinstance(enriched[0]["company_context"], str)
        assert len(enriched[0]["pain_points"]) > 0
        assert len(enriched[0]["value_prop"]) > 0
        assert len(enriched[0]["company_context"]) > 0

    def test_enrichment_varies_by_industry(self):
        """Test enrichment generates different content for different industries."""
        enricher = DataEnricher()  # Mock mode

        saas_prospect = {
            "company_name": "TestSaaS",
            "industry": "SaaS",
            "job_title": "CEO",
            "contact_name": "Test",
            "location": "Berlin",
        }
        ecom_prospect = {
            "company_name": "TestEcom",
            "industry": "E-commerce",
            "job_title": "CEO",
            "contact_name": "Test",
            "location": "Berlin",
        }

        saas_enriched = enricher.enrich_prospects([saas_prospect])
        ecom_enriched = enricher.enrich_prospects([ecom_prospect])

        # Different industries should produce different context
        assert saas_enriched[0]["company_context"] != ecom_enriched[0]["company_context"]
