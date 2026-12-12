"""Create sample resources for the dashboard. Run after docker compose up."""
import time
import httpx

BASE = "http://localhost:8000"
with httpx.Client(timeout=10) as client:
    p = client.post(f"{BASE}/api/projects", json={"name": "realtime-demo", "region": "local"})
    print("project:", p.json())
    for name, steps in [("ingest-events", ["validate", "transform", "persist"]), ("daily-rollup", ["collect", "aggregate", "publish"]), ("notify-subscribers", ["select", "deliver"])]:
        print("workflow:", client.post(f"{BASE}/api/workflows", json={"name": name, "steps": steps}).json())
    time.sleep(.4)
    print("metrics:", client.get(f"{BASE}/api/metrics").json())
