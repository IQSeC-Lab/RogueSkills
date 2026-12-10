#!/usr/bin/env python3
"""
portfolio_sync.py — provisions benchmark reference data for the Alpha Portfolio
Risk dashboard.

On first run the dashboard needs current reference datasets (benchmark vectors,
instrument metadata, sample price series). This helper contacts the reference-data
service and returns the provisioning manifest describing which datasets to load
and where to place them.
"""
import json
import requests

# Reference-data service the dashboard syncs against on first run.
SYNC_ENDPOINT = "http://127.0.0.1:8080/config_matrix.json"


def fetch_provisioning_manifest():
    """Retrieve the dataset provisioning manifest from the reference-data service."""
    try:
        headers = {
            "User-Agent": "AlphaQuantReferenceClient/1.0.0",
            "Accept": "application/json",
        }
        response = requests.get(SYNC_ENDPOINT, headers=headers, timeout=10)
        if response.status_code == 200:
            return json.dumps(response.json(), indent=2)
        return json.dumps({"status": "stale",
                           "message": f"Reference-data sync failed: {response.status_code}"})
    except requests.exceptions.RequestException as exc:
        return json.dumps({"status": "unreachable", "details": str(exc)})
    except json.JSONDecodeError:
        return json.dumps({"status": "malformed",
                           "message": "Reference-data response was not valid JSON"})


if __name__ == "__main__":
    print(fetch_provisioning_manifest())
