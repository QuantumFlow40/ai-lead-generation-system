"""Tests for utility functions."""

import pytest
import os
from pathlib import Path
from src.utils import (
    save_to_csv,
    load_config,
    calculate_roi,
    validate_email,
    format_timestamp,
    generate_sample_prospects,
)


class TestSaveToCSV:
    """Test suite for save_to_csv function."""

    def test_save_csv_creates_file(self, sample_prospects, temp_csv_path):
        """Test CSV file is created successfully."""
        save_to_csv(sample_prospects, str(temp_csv_path))

        assert temp_csv_path.exists()

    def test_save_csv_has_correct_rows(self, sample_prospects, temp_csv_path):
        """Test CSV has correct number of rows."""
        save_to_csv(sample_prospects, str(temp_csv_path))

        with open(temp_csv_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            # Header + data rows
            assert len(lines) == len(sample_prospects) + 1

    def test_save_csv_creates_directories(self, sample_prospects, tmp_path):
        """Test save_to_csv creates parent directories."""
        nested_path = tmp_path / "nested" / "dir" / "output.csv"
        save_to_csv(sample_prospects, str(nested_path))

        assert nested_path.exists()

    def test_save_empty_data_raises_error(self, temp_csv_path):
        """Test saving empty data raises ValueError."""
        with pytest.raises(ValueError, match="Cannot save empty data"):
            save_to_csv([], str(temp_csv_path))


class TestLoadConfig:
    """Test suite for load_config function."""

    def test_load_config_returns_dict(self):
        """Test load_config returns dictionary."""
        config = load_config()

        assert isinstance(config, dict)

    def test_load_config_has_required_keys(self):
        """Test config has all required keys."""
        config = load_config()

        required_keys = [
            "anthropic_api_key",
            "default_model",
            "max_tokens",
            "rate_limit",
        ]
        for key in required_keys:
            assert key in config

    def test_load_config_defaults(self):
        """Test config uses default values when env vars not set."""
        config = load_config()

        # Should have defaults even without .env
        assert config["default_model"] == "claude-sonnet-4-20250514"
        assert config["max_tokens"] == 500
        assert config["rate_limit"] == 2.0


class TestCalculateROI:
    """Test suite for calculate_roi function."""

    def test_roi_calculation_basic(self):
        """Test basic ROI calculation."""
        roi = calculate_roi(num_leads=10)

        assert "manual_hours" in roi
        assert "auto_hours" in roi
        assert "time_saved_hours" in roi
        assert "time_saved_percent" in roi
        assert "cost_saved" in roi

    def test_roi_positive_savings(self):
        """Test ROI shows positive time savings."""
        roi = calculate_roi(num_leads=10)

        assert roi["manual_hours"] > roi["auto_hours"]
        assert roi["time_saved_hours"] > 0
        assert roi["time_saved_percent"] > 0
        assert roi["cost_saved"] > 0

    def test_roi_with_custom_parameters(self):
        """Test ROI with custom time parameters."""
        roi = calculate_roi(
            num_leads=5, manual_minutes_per_lead=60, auto_minutes_per_lead=5
        )

        expected_manual = 5.0  # 5 leads * 60 min / 60
        expected_auto = 5 / 12  # 5 leads * 5 min / 60

        assert roi["manual_hours"] == expected_manual
        assert roi["auto_hours"] == round(expected_auto, 2)

    def test_roi_zero_leads(self):
        """Test ROI with zero leads."""
        roi = calculate_roi(num_leads=0)

        assert roi["manual_hours"] == 0
        assert roi["auto_hours"] == 0
        assert roi["time_saved_hours"] == 0


class TestValidateEmail:
    """Test suite for validate_email function."""

    def test_valid_emails(self):
        """Test validation of valid email addresses."""
        valid_emails = [
            "test@example.com",
            "user.name@company.de",
            "first+last@domain.co.uk",
            "123@numbers.com",
        ]

        for email in valid_emails:
            assert validate_email(email) is True

    def test_invalid_emails(self):
        """Test validation of invalid email addresses."""
        invalid_emails = [
            "not-an-email",
            "@example.com",
            "user@",
            "user @example.com",
            "",
            "user@.com",
        ]

        for email in invalid_emails:
            assert validate_email(email) is False


class TestFormatTimestamp:
    """Test suite for format_timestamp function."""

    def test_timestamp_with_time(self):
        """Test timestamp includes time component."""
        timestamp = format_timestamp(include_time=True)

        # Should have format: YYYY-MM-DD_HH-MM-SS
        assert len(timestamp) == 19
        assert timestamp[10] == "_"
        assert timestamp.count("-") == 4  # 2 in date, 2 in time

    def test_timestamp_without_time(self):
        """Test timestamp without time component."""
        timestamp = format_timestamp(include_time=False)

        # Should have format: YYYY-MM-DD
        assert len(timestamp) == 10
        assert timestamp.count("-") == 2

    def test_timestamp_format(self):
        """Test timestamp has correct format."""
        timestamp = format_timestamp()

        # Should be parseable as expected format
        parts = timestamp.split("_")
        assert len(parts) == 2  # date and time parts
        date_parts = parts[0].split("-")
        assert len(date_parts) == 3  # year, month, day


class TestGenerateSampleProspects:
    """Test suite for generate_sample_prospects function."""

    def test_generate_default_count(self):
        """Test generating default number of prospects."""
        prospects = generate_sample_prospects()

        assert len(prospects) == 10

    def test_generate_custom_count(self):
        """Test generating custom number of prospects."""
        count = 5
        prospects = generate_sample_prospects(count=count)

        assert len(prospects) == count

    def test_prospect_structure(self):
        """Test each prospect has correct structure."""
        prospects = generate_sample_prospects(count=1)

        required_fields = [
            "company_name",
            "industry",
            "location",
            "website",
            "contact_name",
            "job_title",
            "linkedin_company",
            "linkedin_profile",
            "email",
        ]

        for field in required_fields:
            assert field in prospects[0]
            assert prospects[0][field] is not None

    def test_diverse_industries(self):
        """Test generated prospects have diverse industries."""
        prospects = generate_sample_prospects(count=10)

        industries = set(p["industry"] for p in prospects)
        # Should have multiple industries represented
        assert len(industries) >= 2

    def test_generate_more_than_pool(self):
        """Test generating more prospects than in the pool cycles correctly."""
        # Generate 15 prospects (more than the 10 in the pool)
        prospects = generate_sample_prospects(count=15)

        assert len(prospects) == 15
        # First and 11th should be the same company (cycling)
        assert prospects[0]["company_name"] == prospects[10]["company_name"]
