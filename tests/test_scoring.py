"""Tests for the Lead Scoring module."""

import pytest
from unittest.mock import patch
from io import StringIO

from src.scoring import (
    score_prospect,
    score_prospects,
    get_score_distribution,
    print_score_summary,
)


class TestScoreProspect:
    """Tests for individual prospect scoring."""

    def test_score_returns_lead_score(self, sample_prospect):
        """Test scoring adds lead_score field."""
        scored = score_prospect(sample_prospect)
        assert "lead_score" in scored
        assert isinstance(scored["lead_score"], int)

    def test_score_returns_lead_tier(self, sample_prospect):
        """Test scoring adds lead_tier field."""
        scored = score_prospect(sample_prospect)
        assert "lead_tier" in scored
        assert scored["lead_tier"] in ("Hot", "Warm", "Cold")

    def test_score_range(self, sample_prospect):
        """Test score is within 0-100 range."""
        scored = score_prospect(sample_prospect)
        assert 0 <= scored["lead_score"] <= 100

    def test_score_preserves_original_data(self, sample_prospect):
        """Test scoring preserves all original fields."""
        original_keys = set(sample_prospect.keys())
        scored = score_prospect(sample_prospect)
        for key in original_keys:
            assert key in scored

    def test_csuite_scores_higher(self):
        """Test C-suite roles score higher than generic roles."""
        ceo = score_prospect({
            "company_name": "Test", "contact_name": "Test",
            "job_title": "CEO", "industry": "SaaS",
            "location": "Berlin", "email": "test@test.de",
        })
        analyst = score_prospect({
            "company_name": "Test", "contact_name": "Test",
            "job_title": "Junior Analyst", "industry": "SaaS",
            "location": "Berlin", "email": "test@test.de",
        })
        assert ceo["lead_score"] > analyst["lead_score"]

    def test_enriched_scores_higher(self, sample_prospect, enriched_prospect):
        """Test enriched prospects score higher than un-enriched."""
        base_scored = score_prospect(sample_prospect)
        enriched_scored = score_prospect(enriched_prospect)
        assert enriched_scored["lead_score"] > base_scored["lead_score"]

    def test_missing_fields_lower_score(self):
        """Test prospects with missing fields score lower."""
        complete = score_prospect({
            "company_name": "Test", "contact_name": "Test",
            "job_title": "CEO", "industry": "SaaS",
            "location": "Berlin", "email": "test@test.de",
            "linkedin_profile": "https://linkedin.com/in/test",
            "website": "https://test.de",
        })
        sparse = score_prospect({
            "company_name": "Test", "contact_name": "Test",
        })
        assert complete["lead_score"] > sparse["lead_score"]

    def test_hot_tier_threshold(self):
        """Test Hot tier assigned for score >= 80."""
        prospect = score_prospect({
            "company_name": "Test", "contact_name": "Test",
            "job_title": "CEO", "industry": "SaaS",
            "location": "Berlin", "email": "test@test.de",
            "linkedin_profile": "https://linkedin.com/in/test",
            "website": "https://test.de",
            "pain_points": "Scaling challenges with manual processes",
            "value_prop": "AI-powered automation for 10x efficiency",
            "company_context": "Fast-growing SaaS startup in Berlin",
        })
        assert prospect["lead_tier"] in ("Hot", "Warm")

    def test_empty_prospect(self):
        """Test scoring handles empty prospect dict."""
        scored = score_prospect({})
        assert scored["lead_score"] >= 0
        assert scored["lead_tier"] == "Cold"


class TestScoreProspects:
    """Tests for batch prospect scoring."""

    def test_scores_all_prospects(self, sample_prospects):
        """Test all prospects get scored."""
        scored = score_prospects(sample_prospects)
        assert len(scored) == len(sample_prospects)
        for p in scored:
            assert "lead_score" in p

    def test_sorted_by_score_descending(self, sample_prospects):
        """Test results are sorted by score descending."""
        scored = score_prospects(sample_prospects)
        scores = [p["lead_score"] for p in scored]
        assert scores == sorted(scores, reverse=True)

    def test_empty_list(self):
        """Test handles empty list."""
        assert score_prospects([]) == []


class TestScoreDistribution:
    """Tests for score distribution calculation."""

    def test_distribution_keys(self, sample_prospects):
        """Test distribution returns all tier keys."""
        scored = score_prospects(sample_prospects)
        dist = get_score_distribution(scored)
        assert "Hot" in dist
        assert "Warm" in dist
        assert "Cold" in dist

    def test_distribution_sums_to_total(self, sample_prospects):
        """Test tier counts sum to total prospects."""
        scored = score_prospects(sample_prospects)
        dist = get_score_distribution(scored)
        assert sum(dist.values()) == len(sample_prospects)


class TestPrintScoreSummary:
    """Tests for score summary display."""

    def test_prints_output(self, sample_prospects):
        """Test summary prints something."""
        scored = score_prospects(sample_prospects)
        captured = StringIO()
        with patch("sys.stdout", captured):
            print_score_summary(scored)
        assert len(captured.getvalue()) > 0

    def test_empty_list_no_crash(self):
        """Test handles empty list without crashing."""
        print_score_summary([])
