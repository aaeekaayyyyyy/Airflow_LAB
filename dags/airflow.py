# Import necessary libraries and modules
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from src.lab import (
    ARTIFACT_FILENAME,
    build_save_model,
    data_preprocessing,
    evaluate_model,
    load_data,
)

# NOTE: XCom pickling enabled via AIRFLOW__CORE__ENABLE_XCOM_PICKLING in docker-compose.

default_args = {
    "owner": "your_name",
    "start_date": datetime(2025, 1, 15),
    "retries": 0,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    "Airflow_Lab1",
    default_args=default_args,
    description="Wine dataset + Random Forest (assignment extension)",
    catchup=False,
) as dag:

    load_data_task = PythonOperator(
        task_id="load_data_task",
        python_callable=load_data,
    )

    data_preprocessing_task = PythonOperator(
        task_id="data_preprocessing_task",
        python_callable=data_preprocessing,
        op_args=[load_data_task.output],
    )

    build_save_model_task = PythonOperator(
        task_id="build_save_model_task",
        python_callable=build_save_model,
        op_args=[data_preprocessing_task.output, ARTIFACT_FILENAME],
    )

    evaluate_model_task = PythonOperator(
        task_id="evaluate_model_task",
        python_callable=evaluate_model,
        op_args=[ARTIFACT_FILENAME, build_save_model_task.output],
    )

    load_data_task >> data_preprocessing_task >> build_save_model_task >> evaluate_model_task

if __name__ == "__main__":
    dag.test()
