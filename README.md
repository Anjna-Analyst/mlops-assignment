
# Minimal MLOps Batch Job

## Overview
This project is a simple batch processing pipeline that:

- Reads configuration from `config.yaml`
- Loads market data from `data.csv`
- Calculates a rolling mean
- Generates a trading signal
- Produces metrics in `metrics.json`
- Logs execution details in `run.log`

---

## Project Structure

```
.
├── run.py
├── config.yaml
├── data.csv
├── requirements.txt
├── Dockerfile
├── metrics.json
├── run.log
└── README.md
```

---

## Requirements

- Python 3.11+
- pandas
- numpy
- PyYAML

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Run the Project

```bash
python run.py \
  --input data.csv \
  --config config.yaml \
  --output metrics.json \
  --log-file run.log
```

---

## Docker

Build the image:

```bash
docker build -t mlops-batch-job .
```

Run the container:

```bash
docker run --rm mlops-batch-job
```

---

## Output

The project generates:

- `metrics.json` – processing metrics
- `run.log` – execution log

Example output:

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4989,
    "latency_ms": 73,
    "seed": 42,
    "status": "success"
}
```
