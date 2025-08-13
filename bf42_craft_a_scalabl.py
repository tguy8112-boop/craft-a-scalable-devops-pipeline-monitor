import os
import requests
import json
import time
from datetime import datetime
from influxdb import InfluxDBClient

# InfluxDB connection settings
INFLUX_HOST = 'localhost'
INFLUX_PORT = 8086
INFLUX_DB = 'devops_pipeline'

# Prometheus connection settings
PROMETHEUS_HOST = 'http://localhost:9090'

# Pipeline monitoring config
PIPELINE_NAME = 'my_pipeline'
PIPELINE_STAGES = ['build', 'deploy', 'test']

# InfluxDB client
influx_client = InfluxDBClient(host=INFLUX_HOST, port=INFLUX_PORT)
influx_client.switch_database(INFLUX_DB)

def get_prometheus_metrics(stage):
    response = requests.get(f'{PROMETHEUS_HOST}/api/v1/query', 
                             params={'query': f'pipeline_{stage}_duration_seconds'})
    metrics = json.loads(response.content)['data']['result'][0]['value'][1]
    return metrics

def send_to_influx(stage, metrics):
    json_body = [
        {
            'measurement': f'{PIPELINE_NAME}_{stage}',
            'time': datetime.now().isoformat(),
            'fields': {
                'duration_seconds': metrics
            }
        }
    ]
    influx_client.write_points(json_body)

def main():
    while True:
        for stage in PIPELINE_STAGES:
            metrics = get_prometheus_metrics(stage)
            send_to_influx(stage, metrics)
        time.sleep(60)  # Monitor every 1 minute

if __name__ == '__main__':
    main()