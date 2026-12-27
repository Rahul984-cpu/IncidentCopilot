# European jobs stopped routing.

The routing list omits eu.

Evidence: sandbox_app/service.py:26-28

Observed: {'region': 'eu', 'route_available': False}

Healthy control: {'region': 'eu', 'route_available': True}
