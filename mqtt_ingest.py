import json
from datetime import datetime, UTC
import paho.mqtt.client as mqtt
from db_writer import write_metric

# MQTT broker settings
BROKER_HOST = "localhost"
BROKER_PORT = 1884

# Topics we want to listen to
# QoS 0 for all (fire and forget)
TOPICS = [
    ("engine/rpm", 0),
    ("engine/temp", 0),
    ("fuel/level", 0),
]

def utc_now_iso():
    # timezone-aware UTC timestamp string
    return datetime.now(UTC).isoformat()

def normalize(topic: str, payload: dict):
    """
    Convert raw MQTT payload + topic into the unified row
    expected by write_metric() / vessel_metrics.
    Returns a dict ready for write_metric().
    """

    sensor_id = payload.get("sensor_id", "unknown_sensor")
    ts_iso = utc_now_iso()

    if topic == "engine/rpm":
        # Example payload:
        # {"sensor_id":"main_engine","rpm":1625,"unit":"RPM"}
        return {
            "sensor_id": sensor_id,
            "timestamp": ts_iso,
            "metric": "engine_rpm",
            "value_numeric": float(payload.get("rpm", 0.0)),
            "unit": payload.get("unit", "RPM"),
            "source_protocol": "mqtt",
            "raw_payload": payload,
        }

    if topic == "engine/temp":
        # Example payload:
        # {"sensor_id":"main_engine_block","temp_c":78.4}
        return {
            "sensor_id": sensor_id,
            "timestamp": ts_iso,
            "metric": "engine_temp_c",
            "value_numeric": float(payload.get("temp_c", 0.0)),
            "unit": "C",
            "source_protocol": "mqtt",
            "raw_payload": payload,
        }

    if topic == "fuel/level":
        # Example payload:
        # {"sensor_id":"primary_tank","level_pct":53.2}
        return {
            "sensor_id": sensor_id,
            "timestamp": ts_iso,
            "metric": "fuel_level_pct",
            "value_numeric": float(payload.get("level_pct", 0.0)),
            "unit": "percent",
            "source_protocol": "mqtt",
            "raw_payload": payload,
        }

    # fallback for any other topic
    return {
        "sensor_id": sensor_id,
        "timestamp": ts_iso,
        "metric": "unknown_metric",
        "value_text": json.dumps(payload),
        "unit": "n/a",
        "source_protocol": "mqtt",
        "raw_payload": payload,
    }

def on_message(client, userdata, msg):
    payload_str = msg.payload.decode("utf-8", errors="replace")
    print(f"[MQTT] topic={msg.topic} payload={payload_str}")

    # parse JSON
    try:
        payload = json.loads(payload_str)
    except json.JSONDecodeError:
        print("[SKIP] bad json")
        return

    # normalize to our DB row
    row = normalize(msg.topic, payload)

    # write to Postgres
    try:
        write_metric(row)
        print("[OK] inserted:", row)
    except Exception as e:
        print("[ERR] DB insert failed:", e)

def main():
    client = mqtt.Client()
    client.on_message = on_message

    # connect to broker
    client.connect(BROKER_HOST, BROKER_PORT, 60)

    # subscribe to all topics in TOPICS
    for topic, qos in TOPICS:
        client.subscribe((topic, qos))
    print("listening on MQTT topics:", [t for (t, _) in TOPICS], "on", f"{BROKER_HOST}:{BROKER_PORT}")

    # blocking loop
    client.loop_forever()

if __name__ == "__main__":
    main()
