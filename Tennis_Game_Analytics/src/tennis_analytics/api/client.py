"""Authenticated HTTP client for the SportRadar Tennis v3 trial API."""

import requests

from tennis_analytics.config import API_KEY

BASE_URL = "https://api.sportradar.com/tennis/trial/v3/en"


def get_json(feed: str) -> dict:
    """Fetch one JSON feed without exposing the API key in the URL or logs."""
    if not API_KEY:
        raise RuntimeError("SPORTRADAR_API_KEY is missing. Add it to the project .env file.")

    try:
        response = requests.get(
            f"{BASE_URL}/{feed}.json",
            headers={"accept": "application/json", "x-api-key": API_KEY},
            timeout=30,
        )
    except requests.exceptions.RequestException:
        raise RuntimeError("Could not reach SportRadar. Check your internet connection and try again.") from None

    if response.status_code == 403:
        raise RuntimeError("SportRadar rejected the key (HTTP 403). Check the key and trial access.")
    if response.status_code == 429:
        raise RuntimeError("SportRadar rate limit reached (HTTP 429). Wait before trying again.")
    if not response.ok:
        raise RuntimeError(f"SportRadar request failed (HTTP {response.status_code}).")
    try:
        payload = response.json()
    except requests.exceptions.JSONDecodeError as exc:
        raise RuntimeError("SportRadar returned a response that was not valid JSON.") from exc
    if not isinstance(payload, dict):
        raise RuntimeError("SportRadar returned an unexpected JSON structure.")
    return payload