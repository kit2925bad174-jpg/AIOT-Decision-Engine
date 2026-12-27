import numpy as np
import pandas as pd
from xgboost import XGBClassifier

np.random.seed(42)

rows = 20000

data = pd.DataFrame({
    "temperature": np.random.uniform(15, 45, rows),
    "humidity": np.random.uniform(20, 95, rows),
    "light": np.random.randint(0, 1024, rows),
    "cpu": np.random.uniform(5, 100, rows),
    "ram": np.random.uniform(10, 100, rows),
    "network": np.random.uniform(1, 100, rows),
    "latency": np.random.uniform(50, 1000, rows),
    "task_size": np.random.uniform(1, 150, rows),
    "privacy": np.random.randint(0, 2, rows)
})


def choose_location(row):

    # Privacy-sensitive workload
    # should remain on the local device.
    if row["privacy"] == 1:
        return 0

    # Large workload + high CPU/RAM
    # should be moved to CLOUD.
    if (
        row["task_size"] > 100
        and (row["cpu"] > 70 or row["ram"] > 85)
        and row["network"] > 20
    ):
        return 2

    # Large workload with good network
    # can use CLOUD.
    if (
        row["task_size"] > 120
        and row["network"] > 20
    ):
        return 2

    # Medium workload with a busy local machine
    # should use EDGE.
    if (
        row["task_size"] >= 50
        and row["cpu"] > 60
        and row["ram"] > 70
        and row["network"] > 20
    ):
        return 1

    # High temperature can also move
    # workload to EDGE.
    if (
        row["temperature"] > 35
        and row["task_size"] >= 50
        and row["network"] > 20
    ):
        return 1

    # Small and normal workloads stay local.
    return 0


data["decision"] = data.apply(choose_location, axis=1)

X = data.drop(columns=["decision"])
y = data["decision"]


model = XGBClassifier(
    n_estimators=250,
    max_depth=6,
    learning_rate=0.08,
    objective="multi:softprob",
    num_class=3,
    eval_metric="mlogloss",
    random_state=42
)

model.fit(X, y)

model.save_model("model/aiot_model.json")


print("========================================")
print("XGBoost model trained successfully!")
print("========================================")
print("0 = LOCAL")
print("1 = EDGE")
print("2 = CLOUD")
print()
print("Training distribution:")
print(y.value_counts().sort_index())
print()
print("Model saved to model/aiot_model.json")