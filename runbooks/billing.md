# A new customer is absent from billing.

The inner join excludes tenants with a null profile.

Evidence: sandbox_app/service.py:35-38

Observed: {'tenants': 1, 'listed': 0}

Healthy control: {'tenants': 1, 'listed': 1}
