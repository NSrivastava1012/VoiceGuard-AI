
import argparse
import math
import statistics
import tempfile
import time

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from fastapi.testclient import TestClient

from src.main import create_app


def run_benchmark(number_of_requests, workers):

    with tempfile.TemporaryDirectory() as temp_dir:

        database_path = str(
            Path(temp_dir) / "benchmark_concurrent.db"
        )

        app = create_app(database_path)

        payload_template = {
            "agent_id": "CONCURRENT_BENCHMARK_AGENT",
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

        latencies = []
        successful_requests = 0
        failed_requests = 0

        def send_request(client, index):
            payload = {
                **payload_template,
                "call_id": f"CONCURRENT_BENCH_{index}",
            }

            request_start = time.perf_counter()

            try:
                response = client.post(
                    "/audit",
                    json=payload,
                )

                latency_ms = (
                    time.perf_counter() - request_start
                ) * 1000

                return (
                    response.status_code == 201,
                    latency_ms,
                    response.status_code,
                )

            except Exception as error:
                latency_ms = (
                    time.perf_counter() - request_start
                ) * 1000

                return (
                    False,
                    latency_ms,
                    str(error),
                )

        with TestClient(app) as client:

            start_time = time.perf_counter()

            with ThreadPoolExecutor(
                max_workers=workers
            ) as executor:

                futures = [
                    executor.submit(
                        send_request,
                        client,
                        index,
                    )
                    for index in range(number_of_requests)
                ]

                for future in as_completed(futures):

                    success, latency, result = future.result()

                    latencies.append(latency)

                    if success:
                        successful_requests += 1
                    else:
                        failed_requests += 1
                        print("Request failed:", result)

            total_time = (
                time.perf_counter() - start_time
            )

        latencies.sort()

        p95_index = math.ceil(
            0.95 * len(latencies)
        ) - 1

        print("\n===== VOICEGUARD CONCURRENT BENCHMARK =====")

        print("Total requests:", number_of_requests)
        print("Concurrent workers:", workers)
        print("Successful requests:", successful_requests)
        print("Failed requests:", failed_requests)

        print(
            "Total execution time:",
            round(total_time, 3),
            "seconds",
        )

        if latencies:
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
                round(successful_requests / total_time, 2),
                "successful requests/second",
            )


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--requests",
        type=int,
        default=1000,
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=10,
    )

    args = parser.parse_args()

    if args.requests < 2:
        parser.error("--requests must be at least 2")

    if args.workers < 1:
        parser.error("--workers must be at least 1")

    run_benchmark(args.requests, args.workers)
