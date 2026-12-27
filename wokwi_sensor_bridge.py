import serial
import requests
import re

PORT = "rfc2217://localhost:4001"
BAUD_RATE = 115200
API_URL = "http://127.0.0.1:8000/execute"

print("========================================")
print(" WOKWI → FASTAPI SENSOR BRIDGE")
print("========================================")
print("Connecting to Wokwi...")
print()

ser = serial.serial_for_url(
    PORT,
    baudrate=BAUD_RATE,
    timeout=1
)

print("Connected to Wokwi!")
print("Sending sensor data to FastAPI...")
print()

while True:
    line = ser.readline().decode(
        "utf-8",
        errors="ignore"
    ).strip()

    if not line:
        continue

    print("WOKWI:", line)

    match = re.search(
        r"Temperature:\s*([\d.-]+).*?"
        r"Humidity:\s*([\d.-]+).*?"
        r"Light:\s*(\d+)",
        line
    )

    if not match:
        continue

    temperature = float(match.group(1))
    humidity = float(match.group(2))
    light = int(match.group(3))

    sensor_data = {
        "temperature": temperature,
        "humidity": humidity,
        "light": light,
        "task_size": 50,
        "privacy": 0
    }

    try:
        response = requests.post(
            API_URL,
            json=sensor_data,
            timeout=10
        )

        if response.status_code == 200:
            result = response.json()

            print(
                f"AI DECISION: {result['decision']} | "
                f"EXECUTED: {result['execution']['location']} | "
                f"TIME: {result['execution']['execution_time_ms']} ms"
            )

        else:
            print(
                "FASTAPI ERROR:",
                response.status_code,
                response.text
            )

    except requests.exceptions.RequestException as error:
        print("FASTAPI CONNECTION ERROR:", error)

    print("----------------------------------------")