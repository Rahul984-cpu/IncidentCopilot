# Normal traffic is throttled.

Parsing the rpm suffix falls back to a limit of five.

Evidence: sandbox_app/service.py:43-46

Observed: {'configured': '500rpm', 'request_six': 429}

Healthy control: {'configured': '500rpm', 'request_six': 200}
