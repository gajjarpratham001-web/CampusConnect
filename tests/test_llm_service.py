"""
Tests for LLM Service module
"""

import pytest
from unittest.mock import patch, MagicMock

from core.llm_service import (
    build_system_context,
    call_gemini_api,
    call_openai_api,
    ask_assistant
)


def test_build_system_context_with_teams():
    project = {
        "project_title": "AI Healthcare",
        "essential_skills": ["Python", "SQL"],
        "project_topics": ["AI"],
        "required_weekly_hours": 15
    }
    teams = [
        {
            "team_id": "TEAM_001",
            "overall_score": 93.33,
            "metrics": {"role_diversity": 100.0},
            "students": [
                {
                    "student_id": "S001",
                    "name": "Alice",
                    "preferred_role": "Developer",
                    "experience_level": "Beginner",
                    "technical_skills": ["Python"]
                }
            ]
        }
    ]

    context = build_system_context(project, {}, teams)
    assert "AI Healthcare" in context
    assert "TEAM_001" in context
    assert "Alice" in context
    assert "93.33%" in context


def test_ask_assistant_requires_api_key():
    with pytest.raises(ValueError, match="Please provide an API key"):
        ask_assistant([], {}, {}, [], "")


@patch("requests.post")
def test_call_gemini_api_success(mock_post):
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.json.return_value = {
        "candidates": [
            {
                "content": {
                    "parts": [{"text": "Hello from Gemini AI Assistant!"}]
                }
            }
        ]
    }
    mock_post.return_value = mock_response

    messages = [{"role": "user", "content": "How are the teams?"}]
    response = call_gemini_api(messages, "System prompt", "fake-gemini-key")

    assert response == "Hello from Gemini AI Assistant!"
    assert mock_post.called


@patch("requests.post")
def test_call_openai_api_success(mock_post):
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.json.return_value = {
        "choices": [
            {
                "message": {"content": "Hello from OpenAI GPT!"}
            }
        ]
    }
    mock_post.return_value = mock_response

    messages = [{"role": "user", "content": "Hello"}]
    response = call_openai_api(messages, "System prompt", "sk-fake-openai-key")

    assert response == "Hello from OpenAI GPT!"
    assert mock_post.called


@patch("requests.post")
def test_ask_assistant_routes_by_key_type(mock_post):
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.json.return_value = {
        "candidates": [
            {
                "content": {
                    "parts": [{"text": "Routed to Gemini"}]
                }
            }
        ]
    }
    mock_post.return_value = mock_response

    messages = [{"role": "user", "content": "Test"}]
    res = ask_assistant(messages, {}, {}, [], "AIzaSyFakeGeminiKey")
    assert res == "Routed to Gemini"
