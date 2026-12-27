# An overnight order disappeared.

The export compares local dates to a UTC reporting date.

Evidence: sandbox_app/service.py:39-42

Observed: {'export_date': '2026-12-20', 'included': False}

Healthy control: {'export_date': '2026-12-20', 'included': True}
