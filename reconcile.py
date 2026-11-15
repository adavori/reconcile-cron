#!/usr/bin/env python3
"""Matches the day's transfers against the bank file and approves held ones that match."""

import argparse
import csv
import io
import os
import subprocess

import requests

API = os.environ["API_BASE"]
api = requests.Session()
api.headers["Authorization"] = f"Bearer {os.environ['LIVE_KEY']}"


def console_token() -> str:
    login = {"username": os.environ["CONSOLE_USER"], "password": os.environ["CONSOLE_PASSWORD"]}
    response = requests.post(f"{API}/console/login", json=login, timeout=30)
    response.raise_for_status()
    return response.json()["token"]


def bank_file(day: str) -> set[tuple[str, int]]:
    text = subprocess.run(
        ["ssh", os.environ["DATA_SSH"], f"cat /srv/settlement/{day}.csv"],
        check=True, capture_output=True, text=True,
    ).stdout
    return {(row["reference"], int(row["amount_minor"])) for row in csv.DictReader(io.StringIO(text))}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", required=True)
    day = parser.parse_args().date
    settled = bank_file(day)
    admin = requests.Session()
    admin.headers["Authorization"] = f"Bearer {console_token()}"
    held = admin.get(f"{API}/admin/transfers", params={"status": "held"}, timeout=30).json()["transfers"]
    for transfer in held:
        if (transfer["reference"], transfer["amount_minor"]) in settled:
            admin.post(f"{API}/admin/transfers/{transfer['id']}/approve", timeout=30).raise_for_status()
            print("approved", transfer["id"])
    transfers = api.get(f"{API}/transfers", timeout=30).json()["transfers"]
    print(len(transfers), "transfers,", len(settled), "lines in the bank file")


if __name__ == "__main__":
    main()
