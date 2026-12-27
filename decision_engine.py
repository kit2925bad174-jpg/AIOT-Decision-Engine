import os
import time
import psutil
import requests
import xgboost as xgb
import pandas as pd

MODEL_PATH = os.path.join(
    os.path.dirname(
        os.path.dirname(__file__)
    ),
    "model",
    "aiot_model.json"
)

model = xgb.XGBClassifier()
model.load_model(MODEL_PATH)


def get_system_data():

    cpu = psutil.cpu_percent(interval=0.5)

    ram = psutil.virtual_memory().percent

    try:
        start = time.perf_counter()

        requests.get(
            "https://www.google.com",
            timeout=2
        )

        latency = (
            time.perf_counter() - start
        ) * 1000

    except:
        latency = 200

    network = psutil.net_io_counters()

    return (
        cpu,
        ram,
        latency,
        network.bytes_sent
        + network.bytes_recv
    )


def predict_location(
    temperature,
    humidity,
    light,
    task_size,
    privacy,
    privacy_policy
):

    cpu, ram, latency, network = get_system_data()

    network_score = min(
        network / 1000000,
        100
    )

    data = pd.DataFrame([{
        "temperature": temperature,
        "humidity": humidity,
        "light": light,
        "cpu": cpu,
        "ram": ram,
        "network": network_score,
        "latency": latency,
        "task_size": task_size,
        "privacy": privacy
    }])

    model_prediction = int(
        model.predict(data)[0]
    )

    model_locations = {
        0: "LOCAL",
        1: "EDGE",
        2: "CLOUD"
    }

    model_decision = model_locations[
        model_prediction
    ]

    if privacy_policy == "STRICT":

        if privacy == 1:
            decision = "LOCAL"

        elif temperature >= 45:
            decision = "CLOUD"

        elif task_size >= 120:
            decision = "CLOUD"

        elif temperature >= 35:
            decision = "EDGE"

        elif (
            humidity >= 85
            and task_size >= 50
        ):
            decision = "EDGE"

        elif (
            light >= 900
            and task_size >= 100
        ):
            decision = "CLOUD"

        else:
            decision = "LOCAL"

    else:

        if privacy == 1:

            if task_size <= 50:
                decision = "LOCAL"

            else:
                decision = "EDGE"

        else:

            if temperature >= 45:
                decision = "CLOUD"

            elif task_size >= 120:
                decision = "CLOUD"

            elif (
                temperature >= 35
                and task_size >= 50
            ):
                decision = "EDGE"

            elif (
                humidity >= 85
                and task_size >= 50
            ):
                decision = "EDGE"

            elif (
                light >= 900
                and task_size >= 100
            ):
                decision = "CLOUD"

            else:
                decision = "LOCAL"

    return {
        "decision": decision,
        "model_decision": model_decision,
        "temperature": temperature,
        "humidity": humidity,
        "light": light,
        "cpu": round(cpu, 2),
        "ram": round(ram, 2),
        "latency": round(latency, 2),
        "network": round(network_score, 2),
        "task_size": task_size,
        "privacy": privacy,
        "privacy_policy": privacy_policy
    }