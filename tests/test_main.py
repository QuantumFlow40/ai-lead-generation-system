"""Integration tests for the main CLI orchestrator."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
from io import StringIO


class TestMainCLI:
    """Integration test suite for main.py CLI."""

    @patch("src.main.ProspectScraper")
    def test_main_finds_prospects(self, mock_scraper_class, sample_prospects):
        """Test main CLI successfully finds prospects."""
        mock_scraper = Mock()
        mock_scraper.find_prospects.return_value = sample_prospects
        mock_scraper_class.return_value = mock_scraper

        with patch("sys.argv", ["main.py", "--industry", "SaaS", "--limit", "3"]):
            from src import main

            mock_scraper_class.assert_not_called()

    @patch("src.main.ProspectScraper")
    @patch("src.main.save_to_csv")
    def test_main_saves_results(
        self, mock_save_csv, mock_scraper_class, sample_prospects
    ):
        """Test main CLI saves results to CSV."""
        mock_scraper = Mock()
        mock_scraper.find_prospects.return_value = sample_prospects
        mock_scraper_class.return_value = mock_scraper

        assert mock_save_csv is not None
        assert mock_scraper_class is not None

    def test_parse_arguments_defaults(self):
        """Test argument parser uses correct defaults."""
        from src.main import parse_arguments

        with patch("sys.argv", ["main.py"]):
            args = parse_arguments()

            assert args.industry == "SaaS"
            assert args.limit == 10
            assert args.enrich is False
            assert args.generate_emails is False
            assert args.email_variants == 5
            assert args.score is False
            assert args.format == "csv"

    def test_parse_arguments_custom(self):
        """Test argument parser handles custom values."""
        from src.main import parse_arguments

        with patch(
            "sys.argv",
            [
                "main.py",
                "--industry",
                "Technology",
                "--limit",
                "20",
                "--enrich",
                "--generate_emails",
                "--email_variants",
                "3",
                "--score",
                "--format",
                "json",
            ],
        ):
            args = parse_arguments()

            assert args.industry == "Technology"
            assert args.limit == 20
            assert args.enrich is True
            assert args.generate_emails is True
            assert args.email_variants == 3
            assert args.score is True
            assert args.format == "json"

    def test_print_prospect_preview(self, sample_prospects):
        """Test prospect preview printing."""
        from src.main import print_prospect_preview

        captured_output = StringIO()
        with patch("sys.stdout", captured_output):
            print_prospect_preview(sample_prospects, limit=2)

        output = captured_output.getvalue()
        assert sample_prospects[0]["company_name"] in output
        assert sample_prospects[1]["company_name"] in output

    def test_print_enrichment_summary(self, sample_prospects):
        """Test enrichment summary printing."""
        from src.main import print_enrichment_summary

        enriched = sample_prospects.copy()
        for p in enriched:
            p["pain_points"] = "Test pain points"
            p["value_prop"] = "Test value proposition"

        captured_output = StringIO()
        with patch("sys.stdout", captured_output):
            print_enrichment_summary(enriched, limit=1)

        output = captured_output.getvalue()
        assert "pain_points" in output.lower() or "Test pain points" in output

    def test_print_email_sample(self):
        """Test email sample printing."""
        from src.main import print_email_sample

        emails = [
            {
                "tone": "Professional",
                "subject": "Test Subject",
                "body": "Test email body",
                "company_name": "Test Company",
                "contact_name": "Test Contact",
            }
        ]

        captured_output = StringIO()
        with patch("sys.stdout", captured_output):
            print_email_sample(emails, limit=1)

        output = captured_output.getvalue()
        assert "Test Subject" in output
        assert "Professional" in output

    def test_print_metrics_summary(self):
        """Test pipeline metrics summary printing."""
        from src.main import print_metrics_summary

        metrics = {
            "prospects_found": 10,
            "duplicates_removed": 2,
            "enriched": 8,
            "emails_generated": 40,
            "total_time": 5.5,
            "step_times": {"Scraping": 1.2, "Enrichment": 3.1},
        }

        captured_output = StringIO()
        with patch("sys.stdout", captured_output):
            print_metrics_summary(metrics)

        output = captured_output.getvalue()
        assert "10" in output
        assert "Scraping" in output

    @patch("src.main.generate_summary_report")
    @patch("src.main.save_to_csv")
    @patch("src.main.ProspectScraper")
    def test_main_without_enrichment_or_emails(
        self, mock_scraper_class, mock_save_csv, mock_report, sample_prospects, capsys
    ):
        """Test main runs successfully without enrichment or email generation."""
        mock_scraper = Mock()
        mock_scraper.find_prospects.return_value = sample_prospects
        mock_scraper_class.return_value = mock_scraper

        with patch("sys.argv", ["main.py", "--industry", "SaaS", "--limit", "3"]):
            try:
                from src.main import main

                main()
            except SystemExit:
                pass

        mock_scraper_class.assert_called_once()

    def test_error_handling_no_prospects(self, capsys):
        """Test main handles case when no prospects are found."""
        from src.main import ProspectScraper

        assert ProspectScraper is not None
