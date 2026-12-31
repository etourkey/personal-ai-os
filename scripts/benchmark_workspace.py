"""Measure local API payload/latency and recall using synthetic temporary data.

Run from the checkout with: PYTHONPATH=. python scripts/benchmark_workspace.py
Use --legacy only from the matching baseline checkout with this script available.
"""
import argparse
import os
import statistics
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from fastapi.testclient import TestClient
from ai_os.os_kernel import AIOperatingSystem
from ai_os.storage import write_json
from gui.backend.server import create_app
from multi_agent.agents import default_agents
from multi_agent.coordinator import Coordinator


def run(memories_count, runs_count, repeats, legacy):
    with tempfile.TemporaryDirectory(prefix="paios-bench-") as tmp:
        previous = os.environ.get("PAIOS_STORAGE")
        os.environ["PAIOS_STORAGE"] = tmp
        try:
            root = Path(tmp)
            kernel = AIOperatingSystem(root)
            timestamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            memories = [
                dict(id=str(i), text=f"synthetic irrelevant memory number {i} " + "sample " * 15,
                     timestamp=timestamp, emotion_score=.5, importance=.5,
                     last_accessed=timestamp, last_decayed=None)
                for i in range(memories_count)
            ]
            memories[-1]["text"] = "unique orchard apples"
            write_json(root / "memory.json", memories)
            state = Coordinator(root).state()
            roles = default_agents()
            state["history"] = [
                dict(run_id=str(i), query=f"synthetic run {i}",
                     responses=[dict(name=a.name, role=a.role, output="x"*400, reasoning_trace=[],
                                     timestamp=timestamp, memory_ids=[], mode="offline", proposals=[])
                                for a in roles],
                     synthesis=dict(summary="x"*2500), status="completed")
                for i in range(runs_count)
            ]
            write_json(root / "agent_state.json", state)
            with TestClient(create_app()) as client:
                def body_bytes(paths):
                    total = 0
                    for path in paths:
                        response = client.get(path)
                        response.raise_for_status()
                        total += len(response.content)
                    return total

                def measure(label, call, unit):
                    times, result = [], None
                    for _ in range(repeats):
                        start = time.perf_counter()
                        result = call()
                        times.append((time.perf_counter() - start) * 1000)
                    print(f"{label}: median {statistics.median(times):.1f} ms; {result} {unit}")

                startup = ["/memory", "/goals", "/identity", "/agents/state", "/health"] if legacy else ["/workspace/today", "/health"]
                memory = ["/memory"] if legacy else ["/workspace/memory?offset=0&limit=50"]
                measure("Initial workspace endpoints (sequential)", lambda: body_bytes(startup), "response bytes")
                measure("Open memory collection", lambda: body_bytes(memory), "response bytes")
                recall_options = {} if legacy else {"mark_accessed": False}
                measure("Top-k recall", lambda: kernel.memory.retrieve_relevant(
                    query="orchard apples", **recall_options)[0].text, "(top result)")
        finally:
            if previous is None:
                os.environ.pop("PAIOS_STORAGE", None)
            else:
                os.environ["PAIOS_STORAGE"] = previous


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--memories", type=int, default=10000)
    parser.add_argument("--runs", type=int, default=2000)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--legacy", action="store_true")
    args = parser.parse_args()
    if min(args.memories, args.repeats) < 1 or args.runs < 0:
        parser.error("memories and repeats must be positive; runs cannot be negative")
    run(args.memories, args.runs, args.repeats, args.legacy)
