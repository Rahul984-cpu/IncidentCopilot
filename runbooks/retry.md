# Deliveries stop during throttling.

The retry loop exits on the first 429.

Evidence: sandbox_app/service.py:77-83

Observed: {'attempts': 1, 'last_status': 429}

Healthy control: {'attempts': 3, 'last_status': 200}
