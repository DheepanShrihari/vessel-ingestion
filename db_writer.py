import psycopg2
import json
from datetime import datetime

def write_metric(row):
    """
    Inserts a normalized metric into the vessel_metrics table.

    Required fields in `row`:
      - sensor_id (str)
      - metric (str)
      - source_protocol (str)
    Optional:
      - value_numeric (float)
      - value_text (str)
      - unit (str)
      - timestamp (ISO string)
      - raw_payload (dict)
    """

    conn = psycopg2.connect(
        dbname="maritime",
        user="postgres",
        password="SQL",  # replace with your pgAdmin password
        host="localhost",
        port=5433  # based on your pgAdmin connection
    )

    cur = conn.cursor()
    ts = row.get("timestamp", datetime.utcnow().isoformat())

    cur.execute(
        """
        INSERT INTO vessel_metrics
        (sensor_id, ts, metric, value_numeric, value_text, unit, source_protocol, raw_payload)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            row["sensor_id"],
            ts,
            row["metric"],
            row.get("value_numeric"),
            row.get("value_text"),
            row.get("unit"),
            row["source_protocol"],
            json.dumps(row.get("raw_payload"))
        )
    )

    conn.commit()
    cur.close()
    conn.close()


if __name__ == "__main__":
    test_row = {
        "sensor_id": "demo_rpm_sensor",
        "timestamp": datetime.utcnow().isoformat(),
        "metric": "engine_rpm",
        "value_numeric": 1575.0,
        "unit": "RPM",
        "source_protocol": "modbus",
        "raw_payload": {"register_1001": 1575}
    }

    write_metric(test_row)
    print("ok")
