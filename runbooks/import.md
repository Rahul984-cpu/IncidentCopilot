# Blank coupons break import.

The importer calls strip on a null discount.

Evidence: sandbox_app/service.py:47-53

Observed: {'status': 500, 'error': 'AttributeError'}

Healthy control: {'status': 200}
