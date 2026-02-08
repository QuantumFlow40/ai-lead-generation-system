"""Pytest configuration and fixtures for the test suite.

This module provides shared fixtures for testing all components of the
lead generation system with mocked external dependencies.
"""

import pytest
from typing import Dict, List, Any


@pytest.fixture
def sample_prospect() -> Dict[str, str]:
    """Provide a single sample prospect for testing.

    Returns:
        Dictionary with standard prospect fields.
    """
    return {
        "company_name": "TechVision GmbH",
        "contact_name": "Anna Schmidt",
        "job_title": "Head of Sales",
        "location": "Munich",
        "industry": "SaaS",
        "website": "www.techvision.de",
        "linkedin_company": "https://linkedin.com/company/techvision-gmbh",
        "linkedin_profile": "https://linkedin.com/in/anna-schmidt",
        "email": "a.schmidt@techvision.de",
    }


@pytest.fixture
def sample_prospects() -> List[Dict[str, str]]:
    """Provide multiple sample prospects for testing.

    Returns:
        List of prospect dictionaries.
    """
    return [
        {
            "company_name": "TechVision GmbH",
            "contact_name": "Anna Schmidt",
            "job_title": "Head of Sales",
            "location": "Munich",
            "industry": "SaaS",
            "website": "www.techvision.de",
            "linkedin_company": "https://linkedin.com/company/techvision-gmbh",
            "linkedin_profile": "https://linkedin.com/in/anna-schmidt",
            "email": "a.schmidt@techvision.de",
        },
        {
            "company_name": "DataFlow Solutions",
            "contact_name": "Markus Weber",
            "job_title": "VP of Marketing",
            "location": "Berlin",
            "industry": "SaaS",
            "website": "www.dataflow-solutions.com",
            "linkedin_company": "https://linkedin.com/company/dataflow-solutions",
            "linkedin_profile": "https://linkedin.com/in/markus-weber",
            "email": "m.weber@dataflow-solutions.com",
        },
        {
            "company_name": "CloudBridge AG",
            "contact_name": "Julia Becker",
            "job_title": "CTO",
            "location": "Frankfurt",
            "industry": "Technology",
            "website": "www.cloudbridge.de",
            "linkedin_company": "https://linkedin.com/company/cloudbridge-ag",
            "linkedin_profile": "https://linkedin.com/in/julia-becker",
            "email": "j.becker@cloudbridge.de",
        },
    ]


@pytest.fixture
def enriched_prospect() -> Dict[str, str]:
    """Provide a prospect with enrichment data.

    Returns:
        Dictionary with prospect and enrichment fields.
    """
    return {
        "company_name": "TechVision GmbH",
        "contact_name": "Anna Schmidt",
        "job_title": "Head of Sales",
        "location": "Munich",
        "industry": "SaaS",
        "website": "www.techvision.de",
        "linkedin_company": "https://linkedin.com/company/techvision-gmbh",
        "linkedin_profile": "https://linkedin.com/in/anna-schmidt",
        "email": "a.schmidt@techvision.de",
        "pain_points": "Manual lead qualification process taking too much time",
        "value_prop": "AI-powered automation that qualifies leads 10x faster",
        "company_context": "Recently secured Series B funding",
    }


@pytest.fixture
def mock_api_response() -> Dict[str, Any]:
    """Provide mock Claude API response.

    Returns:
        Dictionary mimicking anthropic API response structure.
    """
    return {
        "id": "msg_test123",
        "type": "message",
        "role": "assistant",
        "content": [
            {
                "type": "text",
                "text": "Pain Points: Manual lead qualification process taking too much time\n\nValue Proposition: AI-powered automation that qualifies leads 10x faster\n\nCompany Context: Recently secured Series B funding",
            }
        ],
        "model": "claude-sonnet-4-20250514",
        "stop_reason": "end_turn",
    }


@pytest.fixture
def mock_email_response() -> Dict[str, Any]:
    """Provide mock Claude API response for email generation.

    Returns:
        Dictionary mimicking anthropic API response for emails.
    """
    return {
        "id": "msg_email123",
        "type": "message",
        "role": "assistant",
        "content": [
            {
                "type": "text",
                "text": "Subject: Transform your lead qualification process\n\nHi Anna,\n\nI noticed TechVision is scaling rapidly. Most SaaS companies struggle with manual lead qualification.\n\nWe help companies like yours qualify leads 10x faster. Worth a conversation?\n\nBest regards,\n[Your Name]",
            }
        ],
        "model": "claude-sonnet-4-20250514",
        "stop_reason": "end_turn",
    }


@pytest.fixture
def temp_csv_path(tmp_path):
    """Provide temporary CSV file path for testing.

    Args:
        tmp_path: Pytest built-in fixture for temporary directory.

    Returns:
        Path object for a temporary CSV file.
    """
    return tmp_path / "test_output.csv"
