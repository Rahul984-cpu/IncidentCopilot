# Large dashboards load slowly.

An extra query runs for every order.

Evidence: sandbox_app/service.py:68-76

Observed: {'orders': 600, 'queries': 601}

Healthy control: {'orders': 600, 'queries': 1}
