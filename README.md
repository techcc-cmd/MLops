# MLOps Task Pipeline

A production-quality machine learning data pipeline designed to generate trading signals based on rolling means.

## Setup
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage
```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

## Docker
```bash
docker build -t mlops-pipeline .
docker run --rm mlops-pipeline
```
