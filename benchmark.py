
import time
import math
import requests

URL = "http://localhost:8000/protected"

# Paste your generated API key here.
API_KEY = "sk_live_i9_047yaHEx92E7cQhDa9tCXqKiFSXFr46KZDB35-FI"

HEADERS = {
    "X-API-Key": API_KEY
}
session = requests.Session()

TOTAL_REQUESTS = 200
WARMUP_REQUESTS = 10

latencies = []
status_codes = []

# Warm-up: these requests are not included in measurements.
print("Warming up...")
for _ in range(WARMUP_REQUESTS):
    response = session.get(URL, headers=HEADERS, timeout=10)

    if response.status_code != 200:
        print("Warm-up failed:", response.status_code)
        raise SystemExit

print("Starting benchmark...")

start_time = time.perf_counter()

for _ in range(TOTAL_REQUESTS):
    request_start = time.perf_counter()

    response = session.get(URL, headers=HEADERS, timeout=10)

    request_end = time.perf_counter()

    latency_ms = (request_end - request_start) * 1000

    latencies.append(latency_ms)
    status_codes.append(response.status_code)

end_time = time.perf_counter()
session.close()

# Calculate metrics.
total_time = end_time - start_time

average_latency = sum(latencies) / len(latencies)

sorted_latencies = sorted(latencies)
p95_index = math.ceil(0.95 * len(sorted_latencies)) - 1
p95_latency = sorted_latencies[p95_index]

throughput = TOTAL_REQUESTS / total_time

successful = status_codes.count(200)
rejected = status_codes.count(429)
other_errors = TOTAL_REQUESTS - successful - rejected

print("\n========== BENCHMARK RESULTS ==========")
print(f"Total requests: {TOTAL_REQUESTS}")
print(f"Successful requests: {successful}")
print(f"Rate-limited requests: {rejected}")
print(f"Other errors: {other_errors}")
print(f"Total time: {total_time:.3f} seconds")
print(f"Average latency: {average_latency:.2f} ms")
print(f"P95 latency: {p95_latency:.2f} ms")
print(f"Throughput: {throughput:.2f} requests/second")
print("=======================================")
