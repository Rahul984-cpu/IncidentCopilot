# Orders arrive with missing items.

The serializer limits arrays to 25 items.

Evidence: sandbox_app/service.py:23-25

Observed: {'sent': 30, 'received': 25}

Healthy control: {'sent': 30, 'received': 30}
