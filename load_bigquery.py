import requests
import pandas as pd
from dotenv import load_dotenv
import os
from datetime import datetime
from google.cloud import bigquery

load_dotenv()

def load_api_bq():
    # load environment variables
    api_url = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd"
    project_id = os.getenv("PROJECT_ID")
    dataset_id = os.getenv("DATASET_ID")
    table_name = os.getenv("TABLE_NAME")

    # fetch data from API
    response = requests.get(api_url)
    data = response.json()
    df= pd.json_normalize(data) 

    # select relevant columns
    df['load_date'] = datetime.now()
    mask = ['id', 'symbol', 'name', 'current_price', 'market_cap', 'total_volume', 'load_date']
    df = df[mask]
       
    # initialize BigQuery client
    client = bigquery.Client(project=project_id)
    table_ref = f'{project_id}.{dataset_id}.{table_name}'

    job_config = bigquery.LoadJobConfig(
        write_disposition= "WRITE_TRUNCATE",
        autodetect= True,)
    
    # load data into BigQuery
    job = client.load_table_from_dataframe(
        df, table_ref, job_config=job_config)
    job.result()  # Wait for the job to complete.
    print(f'Loaded {job.output_rows} rows into {table_ref}.')


if __name__ == "__main__":
    load_api_bq()