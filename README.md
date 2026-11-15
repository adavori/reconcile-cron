# reconcile-cron

Nightly reconciliation of the partner accounts against the bank file: lists every
transfer of the day through the Adavori API, compares it with the settlement file on the
reconciliation box and approves the held transfers that match.

Runs from GitHub Actions (`.github/workflows/nightly.yml`). To run it by hand:

    pip install requests
    python reconcile.py --date 2026-01-31
