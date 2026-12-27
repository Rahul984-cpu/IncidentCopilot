# Payload lengths change during delivery.

JSON reserialization changes the byte representation.

Evidence: sandbox_app/service.py:54-58

Observed: {'input_bytes': 14, 'output_bytes': 13}

Healthy control: {'input_bytes': 14, 'output_bytes': 14}
