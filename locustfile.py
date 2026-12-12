
import os
from locust import HttpUser, task, between


class GatewayUser(HttpUser):
    wait_time = between(0.1, 0.5)

    def on_start(self):
        self.api_key = os.getenv("BENCHMARK_API_KEY")

    @task
    def access_protected_endpoint(self):
        if not self.api_key:
            raise RuntimeError("BENCHMARK_API_KEY environment variable is missing")

        self.client.get(
            "/protected",
            headers={"X-API-Key": self.api_key},
            name="/protected"
        )
