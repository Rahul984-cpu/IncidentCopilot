# A staging label is rejected.

The validation pattern omits hyphens.

Evidence: sandbox_app/service.py:89-93

Observed: {'slug': 'app-stage', 'valid': False}

Healthy control: {'slug': 'app-stage', 'valid': True}
