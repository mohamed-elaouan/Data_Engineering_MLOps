from airflow import DAG
from airflow.providers.google.cloud.transfers.gcs_to_local import GCSToLocalFilesystemOperator
from airflow.providers.google.cloud.operators.gcs import GCSListObjectsOperator
from airflow.operators.python import PythonOperator
from airflow.hooks.base import BaseHook  # ✅ Fixed import
from datetime import datetime
import pandas as pd
import sqlalchemy

# ? Transform Function to load data into SQL database
def load_to_sql(file_path):
    conn = BaseHook.get_connection('postgres_default')  
    engine = sqlalchemy.create_engine(
        f"postgresql+psycopg2://{conn.login}:{conn.password}@user-survival-prediction-titanic_c42f4d-postgres-1:{conn.port}/{conn.schema}" # ! change the name of the container 
    )
    df = pd.read_csv(file_path)
    df.to_sql(name="titanic", con=engine, if_exists="replace", index=False)

with DAG(
    dag_id="extract_titanic_data",
    schedule=None,  # ✅ Fixed
    start_date=datetime(2023, 1, 1),
    catchup=False,
) as dag:
    
    list_files = GCSListObjectsOperator(
        task_id="list_files",
        bucket="titanicdb", 
    )

    download_file = GCSToLocalFilesystemOperator(
        task_id="download_file",
        bucket="titanicdb", 
        object_name="Titanic-Dataset.csv", 
        filename="/tmp/Titanic-Dataset.csv", 
    )

    load_data = PythonOperator(
        task_id="load_to_sql",
        python_callable=load_to_sql,
        op_kwargs={"file_path": "/tmp/Titanic-Dataset.csv"}
    )

    list_files >> download_file >> load_data



