import argparse
import statistics
import tempfile
import time

from pathlib import Path
from fastapi.testclient import TestClient

from src.main import create_app


def run_benchmark(number_of_requests):

    with tempfile.TemporaryDirectory() as temp_dir:

        database_path = str(
            Path(temp_dir) / "benchmark.db"
        )

        app = create_app(database_path)

        latencies = []
        successful_requests = 0

        payload_template = {
            "agent_id": "BENCHMARK_AGENT",
            "turns": [
                {
                    "speaker": "user",
                    "text": "Can you explain my loan?"
                },
                {
                    "speaker": "agent",
                    "text": (
                        "I can explain the loan "
                        "application process."
                    )
                }
            ]
        }

        with TestClient(app) as client:

            start_time = time.perf_counter()

            for index in range(number_of_requests):

                payload = {
                    **payload_template,
                    "call_id": f"BENCH_{index}",
                }

                request_start = time.perf_counter()

                response = client.post(
                    "/audit",
                    json=payload,
                )

                request_end = time.perf_counter()

                latency_ms = (
                    request_end - request_start
                ) * 1000

                latencies.append(latency_ms)

                if response.status_code == 201:
                    successful_requests += 1
                else:
                    print(
                        "Request failed:",
                        response.status_code,
                        response.text,
                    )

            total_time = (
                time.perf_counter() - start_time
            )

        latencies.sort()

        p95_index = int(0.95 * (len(latencies) - 1))

        print("\n===== VOICEGUARD BENCHMARK =====")

        print("Total requests:", number_of_requests)

        print("Successful requests:", successful_requests)

        print("Failed requests:", number_of_requests - successful_requests)

        print(
            "Total execution time:",
            round(total_time, 3),
            "seconds",
        )

        print(
            "Average latency:",
            round(statistics.mean(latencies), 3),
            "ms",
        )

        print(
            "Median latency (P50):",
            round(statistics.median(latencies), 3),
            "ms",
        )

        print(
            "P95 latency:",
            round(latencies[p95_index], 3),
            "ms",
        )

        print(
            "Throughput:",
            round(number_of_requests / total_time, 2),
            "requests/second",
        )


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--requests",
        type=int,
        default=1000,
    )

    args = parser.parse_args()

    if args.requests < 2:
        parser.error("--requests must be at least 2")

    run_benchmark(args.requests)