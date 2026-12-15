
import threading
from unittest.mock import patch

from api.app import app

client = app.test_client()

training_started = threading.Event()
allow_training_to_finish = threading.Event()


def fake_train_model(**kwargs):
    training_started.set()
    allow_training_to_finish.wait(timeout=30)


def test_training_lock():
    try:
        with patch("api.app.train_model", side_effect=fake_train_model):

            # First request: should start training
            first_response = client.post(
                "/api/v1/training-runs",
                json={
                    "train_end": "2025-06-01",
                    "valid_months": 2,
                    "test_months": 2
                }
            )

            assert first_response.status_code == 202
            assert training_started.wait(timeout=5)

            # Second request: should be rejected
            second_response = client.post(
                "/api/v1/training-runs",
                json={
                    "train_end": "2025-06-01",
                    "valid_months": 2,
                    "test_months": 2
                }
            )

            assert second_response.status_code == 409

            print("First request:", first_response.status_code)
            print("Second request:", second_response.status_code)
            print("409 Conflict test PASSED")

    finally:
        allow_training_to_finish.set()
