# Orders repeat on the third page.

The third page reuses the second page offset.

Evidence: sandbox_app/service.py:61-64

Observed: {'page': 3, 'first_id': 11}

Healthy control: {'page': 3, 'first_id': 21}
