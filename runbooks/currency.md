# Japanese totals look too small.

The formatter divides a zero-decimal amount by 100.

Evidence: sandbox_app/service.py:59-60

Observed: {'currency': 'JPY', 'display': 15.0}

Healthy control: {'currency': 'JPY', 'display': 1500}
