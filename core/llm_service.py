"""
CampusConnect - LLM Service Module

Provides Large Language Model integration for:
1. Conversational AI Assistant (Page 8)
2. Lecturer Review Decision Copilot
3. Explaining team evaluation metrics and trade-offs

Uses direct HTTP requests to avoid binary library dependencies
and ensure high compatibility across environments.
"""

import json
import os
import requests


DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"


def get_api_key():
    """Retrieve Gemini API key from environment variable if available."""
    return os.environ.get("GEMINI_API_KEY", "").strip()


def build_system_context(project, result, teams):
    """
    Construct a grounded academic context summarizing project requirements,
    formed teams, and evaluation metrics so the LLM responds accurately.
    """
    context_parts = [
        "You are the CampusConnect AI Academic Assistant and Decision Copilot.",
        "CampusConnect is an Explainable Multi-Agent System for Skills-Based Student Project-Team Formation.",
        "Your role is to help lecturers understand team allocations, explain evaluation metrics, and advise on reallocating students.",
        "\n--- GROUND TRUTH DATA ---"
    ]

    # Project Information
    if isinstance(project, dict) and project:
        title = project.get("project_title") or project.get("title", "Untitled Project")
        essential_skills = project.get("essential_skills", [])
        preferred_skills = project.get("preferred_skills", [])
        topics = project.get("project_topics", [])
        req_roles = project.get("required_roles", [])
        req_hours = project.get("required_weekly_hours", 0)

        context_parts.append(
            f"PROJECT REQUIREMENTS:\n"
            f"- Title: {title}\n"
            f"- Essential Skills: {', '.join(essential_skills) if essential_skills else 'None'}\n"
            f"- Preferred Skills: {', '.join(preferred_skills) if preferred_skills else 'None'}\n"
            f"- Project Topics: {', '.join(topics) if topics else 'None'}\n"
            f"- Required Weekly Hours: {req_hours}\n"
            f"- Required Roles: {', '.join(req_roles) if req_roles else 'None'}"
        )

    # Teams Information
    if isinstance(teams, list) and teams:
        context_parts.append(f"\nFORMED TEAMS ({len(teams)} teams total):")

        for idx, team in enumerate(teams, start=1):
            if not isinstance(team, dict):
                continue

            team_id = team.get("team_id", f"TEAM_{idx:03}")
            overall_score = team.get("overall_score", 0.0)
            metrics = team.get("metrics", {})
            students = team.get("students", [])

            student_summaries = []
            for s in students:
                if isinstance(s, dict):
                    name = s.get("name", s.get("student_id", "Student"))
                    s_id = s.get("student_id", "")
                    role = s.get("preferred_role", "No role")
                    level = s.get("experience_level", "")
                    skills = ", ".join(s.get("technical_skills", []))
                    student_summaries.append(f"  * {name} ({s_id}) | Role: {role} | Exp: {level} | Skills: {skills}")
                else:
                    student_summaries.append(f"  * {s}")

            metrics_summary = ", ".join([f"{k}: {v}%" for k, v in metrics.items()])

            context_parts.append(
                f"[{team_id}] - Overall Score: {overall_score:.2f}%\n"
                f"Metrics: {metrics_summary}\n"
                f"Members ({len(students)} students):\n" + "\n".join(student_summaries)
            )

    context_parts.append(
        "\n--- GUIDELINES ---"
        "\n1. Base your answers strictly on the ground truth data above."
        "\n2. When asked about score differences (e.g., 91.19% vs 93.33%), point out specific metrics such as Role Diversity or Interest Alignment."
        "\n3. When suggesting student reassignments, consider skill balance, roles, and experience levels."
        "\n4. Keep responses structured, professional, concise, and academic."
    )

    return "\n".join(context_parts)


def call_gemini_api(messages, system_instruction, api_key, model=DEFAULT_GEMINI_MODEL):
    """
    Call Google Gemini REST API using standard HTTP requests.
    Supports multi-turn conversation, system instructions, and
    automatic model fallback (gemini-3.8-flash / gemini-2.5-flash / gemini-1.5-flash).
    """
    if not api_key:
        raise ValueError("A Gemini API key is required. Please provide your API key.")

    clean_key = api_key.strip()

    models_to_try = [model]
    for alt in ("gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite", "gemini-2.5-pro", "gemini-3-flash-preview"):
        if alt not in models_to_try:
            models_to_try.append(alt)

    # Build Gemini formatted contents
    gemini_contents = []

    for msg in messages:
        role = msg.get("role")
        content = msg.get("content", "")

        # Map role 'assistant' -> 'model'
        gemini_role = "model" if role == "assistant" else "user"

        gemini_contents.append({
            "role": gemini_role,
            "parts": [{"text": content}]
        })

    payload = {
        "contents": gemini_contents,
        "systemInstruction": {
            "parts": [{"text": system_instruction}]
        },
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 2048
        }
    }

    headers = {"Content-Type": "application/json"}
    last_error = None

    for candidate_model in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{candidate_model}:generateContent?key={clean_key}"

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=45)

            if response.ok:
                data = response.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts:
                        # Extract and concatenate all text parts (filtering out internal thinking parts)
                        text_parts = [
                            p.get("text", "").strip() for p in parts
                            if isinstance(p, dict) and not p.get("thought", False) and p.get("text")
                        ]
                        if not text_parts:
                            text_parts = [
                                p.get("text", "").strip() for p in parts
                                if isinstance(p, dict) and p.get("text")
                            ]
                        combined_text = "\n\n".join([t for t in text_parts if t]).strip()
                        if combined_text:
                            return combined_text

            try:
                error_details = response.json().get("error", {}).get("message", response.text)
            except Exception:
                error_details = response.text

            last_error = f"Gemini API ({response.status_code}) on {candidate_model}: {error_details}"

            # If the API key is completely invalid, fail immediately with clear instructions
            if response.status_code in (400, 403) and ("API_KEY_INVALID" in error_details or "key not valid" in error_details.lower()):
                raise ValueError("Invalid Gemini API Key. Please verify your key at https://aistudio.google.com/.")

        except requests.RequestException as exc:
            last_error = f"Network connection error to Gemini API: {str(exc)}"

    raise RuntimeError(last_error or "Failed to obtain response from Gemini API.")


def call_openai_api(messages, system_instruction, api_key, model="gpt-4o-mini"):
    """Optional support if an OpenAI API key is supplied instead."""
    url = "https://api.openai.com/v1/chat/completions"

    openai_messages = [{"role": "system", "content": system_instruction}]
    for msg in messages:
        openai_messages.append({
            "role": msg.get("role", "user"),
            "content": msg.get("content", "")
        })

    payload = {
        "model": model,
        "messages": openai_messages,
        "temperature": 0.4
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    response = requests.post(url, headers=headers, json=payload, timeout=45)

    if not response.ok:
        try:
            error_details = response.json().get("error", {}).get("message", response.text)
        except Exception:
            error_details = response.text
        raise RuntimeError(f"OpenAI API error ({response.status_code}): {error_details}")

    data = response.json()
    choices = data.get("choices", [])
    if not choices:
        raise RuntimeError("No response choices returned by OpenAI.")

    return choices[0].get("message", {}).get("content", "").strip()


def ask_assistant(messages, project, result, teams, api_key, model=DEFAULT_GEMINI_MODEL):
    """
    Unified entry point for the CampusConnect Assistant.
    Auto-detects Gemini vs OpenAI key format.
    """
    if not api_key:
        raise ValueError("Please provide an API key to enable the AI Assistant.")

    system_instruction = build_system_context(project, result, teams)

    clean_key = api_key.strip()

    if clean_key.startswith("sk-"):
        return call_openai_api(messages, system_instruction, clean_key)
    else:
        return call_gemini_api(messages, system_instruction, clean_key, model=model)
