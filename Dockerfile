FROM apache/airflow:3.1.5-python3.12
RUN pip install --no-cache-dir "psycopg[binary]==3.3.9"
