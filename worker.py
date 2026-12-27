from fastapi import FastAPI
import time
import os

app = FastAPI()

LOCATION = os.getenv("WORKER_LOCATION", "EDGE")


@app.get("/health")
def health():
    return {
        "location": LOCATION,
        "status": "ready"
    }


@app.post("/execute")
def execute_task():
    start = time.perf_counter()

    total = 0

    for i in range(1, 500000):
        total += i * i

    execution_time = (time.perf_counter() - start) * 1000

    return {
        "location": LOCATION,
        "status": "executed",
        "execution_time_ms": round(execution_time, 2),
        "result": total
    }