# Vessel Ingestion Demo

This project is a working prototype to demonstrate the **end-to-end data ingestion flow** for vessel telemetry.  
It simulates real shipboard sensors publishing data via MQTT, processes the incoming messages, normalizes them, and writes them into a PostgreSQL database.

---

## 🔧 Components

### 1. `CREATE TABLE vessel_metrics.txt`
Defines the unified database schema used to store telemetry from any protocol.  
Each row represents one sensor reading with fields like `sensor_id`, `timestamp`, `metric`, `value`, `unit`, and `source_protocol`.

### 2. `db_writer.py`
Python script that connects to PostgreSQL and inserts a single telemetry record.  
This function is reused by all protocol adapters (MQTT, Modbus, SNMP, NMEA, etc.) for standardized writes.

### 3. `mqtt_ingest.py`
The main ingestion listener.  
It subscribes to MQTT topics (`engine/rpm`, `engine/temp`, `fuel/level`), receives JSON payloads, normalizes them into a common structure, and writes them to the database through `db_writer`.

### 4. `Commands on Powershell.txt`
Contains the PowerShell commands used to start the Mosquitto broker, launch the listener, and publish sample data from JSON files.

### 5. `rpm.json`, `temp.json`, `fuel.json`
Simulated sensor payloads:
- **rpm.json** → Engine RPM  
- **temp.json** → Engine temperature  
- **fuel.json** → Fuel level  

---

## 🧠 Ingestion Flow


Publisher (JSON) → Mosquitto Broker → mqtt_ingest.py (Listener) → PostgreSQL (vessel_metrics)


1. The **broker** acts as a message bus for all subsystems.  
2. The **listener** subscribes and processes each incoming JSON message.  
3. Normalized records are written into the unified database for analytics and visualization.  

This same design can scale to multiple protocols or physical interfaces (Modbus, CAN bus, NMEA0183, SNMP) with minimal changes.

---

## 💡 Outcome

This demo successfully proves the ingestion concept:  
- Multi-sensor, multi-topic ingestion from simulated vessel devices  
- Real-time normalization into a unified database structure  
- Seamless scalability to additional maritime OT protocols  
- Foundation for Grafana dashboards and AI-based anomaly detection  

It represents the same architectural flow that will run on vessel edge devices — each adapter containerized and publishing telemetry to a central message bus for further analysis.

---

## ⚠️ Note

Before making this repository public or deploying to production:  
- Replace any hardcoded database passwords in `db_writer.py` with environment variables.  
- Add a `.gitignore` file to exclude local credentials or log files.  
- Use TLS and authentication when connecting to Mosquitto or PostgreSQL.

---

© 2025 Vessel Ingestion Prototype — for educational and engineering demonstration purposes.
