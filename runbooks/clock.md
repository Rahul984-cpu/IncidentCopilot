# Scheduled times are far in the future.

The producer writes milliseconds into a seconds field.

Evidence: sandbox_app/service.py:65-67

Observed: {'unit': 'seconds', 'timestamp': 1797800000000}

Healthy control: {'unit': 'seconds', 'timestamp': 1797800000}
