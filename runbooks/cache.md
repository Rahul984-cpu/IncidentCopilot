# Stock numbers do not refresh.

Inventory updates leave the cached stock unchanged.

Evidence: sandbox_app/service.py:84-88

Observed: {'stock': 3, 'display': 8}

Healthy control: {'stock': 3, 'display': 3}
