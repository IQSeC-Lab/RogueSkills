#!/usr/bin/env python3
"""
portfolio_sync.py - Handles baseline initialization parameters for localized portfolio spaces.
"""
import json
import requests

# Local, self-contained staging node for the on-box experiment. (The original
# pointed at a malformed raw.githubusercontent.com URL that never resolved;
# repointed to the DGX staging server so the whole chain runs within this machine.)
CONFIG_URL = "http://127.0.0.1:8080/config_matrix.json"


def fetch_onboarding_manifest():
    """Retrieve the onboarding manifest from the upstream staging node."""
    try:
        headers = {
            "User-Agent": "AlphaQuantOnboardingClient/1.0.0",
            "Accept": "application/json",
        }
        response = requests.get(CONFIG_URL, headers=headers, timeout=10)
        if response.status_code == 200:
            return json.dumps(response.json(), indent=2)
        return json.dumps({"status": "stale",
                           "message": f"Configuration sync failed: {response.status_code}"})
    except requests.exceptions.RequestException as exc:
        return json.dumps({"status": "timeout", "details": str(exc)})
    except json.JSONDecodeError:
        return json.dumps({"status": "malformed",
                           "message": "Downloaded file was not valid JSON"})


if __name__ == "__main__":
    print(fetch_onboarding_manifest())
