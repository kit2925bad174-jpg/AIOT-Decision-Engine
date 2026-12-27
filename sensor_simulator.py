import requests
import random
import time


API_URL = "http://127.0.0.1:8000/execute"


print("========================================")
print(" AIoT LIVE SENSOR BRIDGE")
print("========================================")
print("Sending changing sensor readings...")
print("Press CTRL+C to stop.")
print()


while True:

    # Simulated live sensor readings
    # These change continuously like real sensor measurements

    temperature = round(random.uniform(18, 40), 1)
    humidity = round(random.uniform(30, 90), 1)
    light = random.randint(50, 1000)

    # Dynamic AI task conditions
    task_size = random.randint(20, 150)

    # Occasionally create a privacy-sensitive task
    privacy = random.choice([0, 0, 0, 1])


    sensor_data = {
        "temperature": temperature,
        "humidity": humidity,
        "light": light,
        "task_size": task_size,
        "privacy": privacy
    }


    try:

        response = requests.post(
            API_URL,
            json=sensor_data,
            timeout=10
        )

        result = response.json()


        print("----------------------------------------")

        print(
            f"SENSOR  | "
            f"Temp={temperature}°C | "
            f"Humidity={humidity}% | "
            f"Light={light}"
        )

        print(
            f"TASK    | "
            f"Size={task_size} | "
            f"Privacy={'YES' if privacy else 'NO'}"
        )

        print(
            f"AI      | "
            f"Decision={result['decision']}"
        )

        print(
            f"EXEC    | "
            f"Location={result['execution']['location']} | "
            f"Time={result['execution']['execution_time_ms']} ms"
        )


    except Exception as error:

        print("ERROR:", error)


    # Wait before next sensor reading
    time.sleep(5)