import streamlit as st
import requests
import pandas as pd
import time

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AIoT Edge-vs-Cloud",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AIoT Edge-vs-Cloud Decision Engine")
st.caption("Live AI workload placement using XGBoost")

# ----------------------------------------
# BACKEND FUNCTIONS
# ----------------------------------------

def get_history():
    try:
        response = requests.get(
            f"{API_URL}/history",
            timeout=3
        )

        if response.status_code == 200:
            return response.json()["data"]

    except Exception:
        pass

    return []


def get_health():
    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=3
        )

        return response.status_code == 200

    except Exception:
        return False


# ----------------------------------------
# BACKEND STATUS
# ----------------------------------------

if get_health():
    st.success("🟢 FastAPI Backend Connected")
else:
    st.error("🔴 FastAPI Backend Offline")
    st.stop()


# ----------------------------------------
# GET DATABASE HISTORY
# ----------------------------------------

rows = get_history()

if not rows:
    st.warning("Waiting for sensor data...")
    st.stop()


columns = [
    "id",
    "timestamp",
    "temperature",
    "humidity",
    "light",
    "cpu",
    "ram",
    "network",
    "latency",
    "task_size",
    "privacy",
    "decision",
    "execution_location",
    "execution_time_ms"
]

df = pd.DataFrame(rows, columns=columns)

latest = df.iloc[0]


# ----------------------------------------
# LATEST SENSOR DATA
# ----------------------------------------

st.subheader("🌡️ Live Sensor Data")

c1, c2, c3 = st.columns(3)

with c1:
    st.metric(
        "Temperature",
        f"{latest['temperature']} °C"
    )

with c2:
    st.metric(
        "Humidity",
        f"{latest['humidity']} %"
    )

with c3:
    st.metric(
        "Light",
        f"{latest['light']}"
    )


# ----------------------------------------
# SYSTEM DATA
# ----------------------------------------

st.subheader("💻 Live System Data")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric(
        "CPU",
        f"{latest['cpu']} %"
    )

with c2:
    st.metric(
        "RAM",
        f"{latest['ram']} %"
    )

with c3:
    st.metric(
        "Network",
        f"{latest['network']}"
    )

with c4:
    st.metric(
        "Latency",
        f"{latest['latency']} ms"
    )


# ----------------------------------------
# AI DECISION
# ----------------------------------------

st.subheader("🧠 AI Decision")

decision = latest["decision"]

if decision == "LOCAL":

    st.success(
        "📱 LOCAL — Workload executed on the local computer"
    )

elif decision == "EDGE":

    st.warning(
        "⚡ EDGE — Workload executed on the Edge worker"
    )

elif decision == "CLOUD":

    st.info(
        "☁️ CLOUD — Workload executed on the Cloud worker"
    )


# ----------------------------------------
# TASK INFORMATION
# ----------------------------------------

st.subheader("📦 Task Information")

c1, c2 = st.columns(2)

with c1:
    st.metric(
        "Task Size",
        latest["task_size"]
    )

with c2:

    privacy = "YES" if latest["privacy"] == 1 else "NO"

    st.metric(
        "Privacy Required",
        privacy
    )


# ----------------------------------------
# EXECUTION
# ----------------------------------------

st.subheader("⚙️ Actual Execution")

c1, c2 = st.columns(2)

with c1:
    st.metric(
        "Execution Location",
        latest["execution_location"]
    )

with c2:
    st.metric(
        "Execution Time",
        f"{latest['execution_time_ms']} ms"
    )


# ----------------------------------------
# WORKLOAD DISTRIBUTION
# ----------------------------------------

st.subheader("📊 Workload Distribution")

decision_counts = df["decision"].value_counts()

st.bar_chart(decision_counts)


# ----------------------------------------
# RECENT HISTORY
# ----------------------------------------

st.subheader("📋 Recent AI Decisions")

display_df = df.copy()

display_df["privacy"] = display_df["privacy"].map({
    0: "NO",
    1: "YES"
})

st.dataframe(
    display_df,
    width="stretch"
)

# ----------------------------------------
# AUTO REFRESH
# ----------------------------------------

st.caption(
    "🔄 Dashboard automatically refreshes every 5 seconds"
)

time.sleep(5)
st.rerun()