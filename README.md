# Airflow lab

Optional course resources:

- [Airflow Lab1 Tutorial Video](https://youtu.be/exFSeGUbn4Q?feature=shared)
- Step-by-step baseline lab (K-Means / elbow): [Airflow Lab-1](https://www.mlwithramin.com/blog/airflow-lab1)

This repository extends that idea with a **different dataset and model**: the **Wine** dataset (CSV derived from [sklearn’s `load_wine`](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_wine.html)) and a **Random Forest classifier**. The workflow is still a linear **Airflow DAG** with `PythonOperator` tasks and XCom between steps.

## What the pipeline does

| Task | Role |
|------|------|
| `load_data_task` | Reads `dags/data/wine.csv`, returns base64-pickled data via XCom. |
| `data_preprocessing_task` | Stratified train/test split, `StandardScaler` on features, returns encoded bundle. |
| `build_save_model_task` | Trains `RandomForestClassifier`, saves `dags/model/wine_rf_artifact.pkl`, pushes JSON metrics (`train_accuracy`, `test_accuracy`). |
| `evaluate_model_task` | Loads the artifact, prints metrics and `classification_report`, returns a small summary dict. |

**DAG id:** `Airflow_Lab1` — defined in [`dags/airflow.py`](dags/airflow.py).  
**Logic:** [`dags/src/lab.py`](dags/src/lab.py).

### Python dependencies (inside Docker)

Containers install extra packages at startup via `_PIP_ADDITIONAL_REQUIREMENTS`: **`pandas`**, **`scikit-learn`**. No local venv is required if you use Docker only.

### XCom

Large frames stay off XCom where possible; serialized blobs use pickle + base64. **`AIRFLOW__CORE__ENABLE_XCOM_PICKLING`** is set in `docker-compose.yaml` so templated references like `task.output` work reliably.

## Project layout

```text
Airflow_LAB/
├── docker-compose.yaml    # Airflow 2.9.2 stack (CeleryExecutor)
├── .env                   # AIRFLOW_UID; optional _AIRFLOW_WWW_USER_* 
├── config/
├── dags/
│   ├── airflow.py         # DAG definition
│   ├── src/
│   │   └── lab.py         # load / preprocess / train / evaluate
│   ├── data/
│   │   └── wine.csv       # 178 rows, 13 features + target (3 classes)
│   └── model/             # created at runtime (gitignore recommended)
├── logs/
├── plugins/
└── working_data/          # mounted at /opt/airflow/working_data
```

Legacy files `dags/data/file.csv` and `dags/data/test.csv` are from the original clustering lab; **the current DAG uses `wine.csv` only**.

## Prerequisites

- **Docker Desktop** (or compatible engine), **≥4 GB** RAM for Docker (8 GB recommended).
- Course links above if you want the original K-Means lab narrative.

## Run Airflow with Docker

From the project root (`Airflow_LAB`):

1. **Ensure folders exist** (if not already):

   ```bash
   mkdir -p dags logs plugins config working_data
   ```

2. **`.env`** — macOS/Linux:

   ```bash
   echo "AIRFLOW_UID=$(id -u)" > .env
   ```

   Add optional admin overrides (example):

   ```env
   _AIRFLOW_WWW_USER_USERNAME=airflow2
   _AIRFLOW_WWW_USER_PASSWORD=airflow2
   ```

3. **First-time database init:**

   ```bash
   docker compose up airflow-init
   ```

4. **Start the stack** (foreground or detached):

   ```bash
   docker compose up
   # or
   docker compose up -d
   ```

   Wait until the webserver reports **HTTP 200** on `/health` in the logs.

5. Open **http://localhost:8080** and sign in with the credentials from `.env` (defaults in compose may be `airflow` / `airflow` unless you overrode them).

6. Enable **Airflow_Lab1** and **Trigger DAG** (recommended for a clean run after code changes).

7. Inspect **evaluate_model_task → Logs** for accuracy and the classification report.

8. **Stop:**

   ```bash
   docker compose down
   ```

### If the last task does not run on an old run

Scheduled or partially completed runs from **before** you renamed or added tasks can leave the final task stuck. **Trigger a new manual run** or **Clear** the affected task / run.

## Compose notes (this repo)

The checked-in `docker-compose.yaml` is based on the [official Airflow 2.9.2 Compose file](https://airflow.apache.org/docs/apache-airflow/2.9.2/docker-compose.yaml), with adjustments such as:

- `AIRFLOW__CORE__LOAD_EXAMPLES: 'false'`
- `AIRFLOW__CORE__ENABLE_XCOM_PICKLING: 'true'`
- `_PIP_ADDITIONAL_REQUIREMENTS` defaulting to `pandas scikit-learn`
- Bind mount for `working_data`
- `airflow-init` creates/chowns `working_data` alongside `logs`, `dags`, `plugins`

For the generic “fetch compose from Apache” flow, see the [Running Airflow in Docker](https://airflow.apache.org/docs/apache-airflow/stable/howto/docker-compose/index.html) guide.

## Airflow references

- [Product](https://airflow.apache.org/)
- [Documentation](https://airflow.apache.org/docs/)
- [GitHub](https://github.com/apache/airflow)

## Local development (optional)

If you run `lab.py` logic outside Docker, install **pandas** and **scikit-learn** in your environment. The DAG itself is meant to execute inside the Airflow containers.
