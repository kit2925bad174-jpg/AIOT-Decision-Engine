from fastapi import FastAPI
from pydantic import BaseModel

from backend.decision_engine import predict_location
from backend.database import init_database, save_reading, get_history

import requests
import time

app = FastAPI(
    title="AIoT Edge-vs-Cloud Decision Engine"
)

init_database()


class SensorData(BaseModel):
    temperature: float
    humidity: float
    light: int
    task_size: float = 50
    privacy: int = 0


current_settings = {
    "task_size": 50,
    "privacy": 0,
    "privacy_policy": "STRICT"
}


@app.get("/")
def home():
    return {
        "project": "AIoT Edge-vs-Cloud Decision Engine",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/settings")
def get_settings():
    return current_settings


@app.post("/settings")
def update_settings(
    task_size: float,
    privacy: int,
    privacy_policy: str = "STRICT"
):
    if privacy_policy not in ["STRICT", "FACTOR"]:
        privacy_policy = "STRICT"

    current_settings["task_size"] = task_size
    current_settings["privacy"] = privacy
    current_settings["privacy_policy"] = privacy_policy

    return current_settings


def execute_local():
    start = time.perf_counter()

    total = 0

    for i in range(1, 500000):
        total += i * i

    execution_time = (
        time.perf_counter() - start
    ) * 1000

    return {
        "location": "LOCAL",
        "status": "executed",
        "execution_time_ms": round(execution_time, 2),
        "result": total
    }


@app.post("/execute")
def execute_task(data: SensorData):

    settings = current_settings

    decision = predict_location(
        data.temperature,
        data.humidity,
        data.light,
        data.task_size,
        data.privacy,
        settings["privacy_policy"]
    )

    location = decision["decision"]

    if location == "LOCAL":

        result = execute_local()

    elif location == "EDGE":

        response = requests.post(
            "http://127.0.0.1:9002/execute",
            timeout=5
        )

        result = response.json()

    else:

        response = requests.post(
            "http://127.0.0.1:9003/execute",
            timeout=5
        )

        result = response.json()

    record = {
        "temperature": data.temperature,
        "humidity": data.humidity,
        "light": data.light,
        "cpu": decision["cpu"],
        "ram": decision["ram"],
        "network": decision["network"],
        "latency": decision["latency"],
        "task_size": data.task_size,
        "privacy": data.privacy,
        "privacy_policy": decision["privacy_policy"],
        "decision": location,
        "execution_location": result["location"],
        "execution_time_ms": result["execution_time_ms"]
    }

    save_reading(record)

    return {
        "sensor_data": {
            "temperature": data.temperature,
            "humidity": data.humidity,
            "light": data.light
        },

        "decision": location,

        "model_decision": decision["model_decision"],

        "system_data": {
            "cpu": decision["cpu"],
            "ram": decision["ram"],
            "network": decision["network"],
            "latency": decision["latency"]
        },

        "task": {
            "size": data.task_size,
            "privacy": data.privacy,
            "privacy_policy": decision["privacy_policy"]
        },

        "execution": result,

        "storage": "Saved to SQLite"
    }


@app.get("/history")
def history():

    rows = get_history()

    return {
        "count": len(rows),
        "data": rows
    }