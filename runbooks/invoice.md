# Retrying checkout duplicates invoices.

The handler inserts a second delivery for the same key.

Evidence: sandbox_app/service.py:29-34

Observed: {'attempts': 2, 'invoices': 2}

Healthy control: {'attempts': 2, 'invoices': 1}
