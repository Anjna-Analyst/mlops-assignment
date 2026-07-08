import argparse
import json
import logging
import time
import sys

import numpy as np
import pandas as pd
import yaml

# -----------------------------
# Command Line Arguments
# -----------------------------
parser = argparse.ArgumentParser(description="Minimal MLOps Batch Job")
parser.add_argument("--input", required=True, help="Input CSV")
parser.add_argument("--config", required=True, help="YAML config")
parser.add_argument("--output", required=True, help="Output metrics.json")
parser.add_argument("--log-file", required=True, help="Log file")

args = parser.parse_args()

start_time = time.time()

logging.basicConfig(
    filename=args.log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

try:

    logging.info("========== Job Started ==========")

    # -----------------------------
    # Load Config
    # -----------------------------
    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

    required = ["seed", "window", "version"]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing config key: {key}")

    np.random.seed(config["seed"])

    logging.info(
        f"Config Loaded | "
        f"Seed={config['seed']} "
        f"Window={config['window']} "
        f"Version={config['version']}"
    )

    # -----------------------------
    # Load Dataset
    # -----------------------------
    try:
        df = pd.read_csv(args.input)
    except Exception:
        raise ValueError("Invalid CSV format.")

    if df.empty:
        raise ValueError("Dataset is empty.")

    # Handle quoted CSV (single-column format)
    if len(df.columns) == 1:

        rows = []

        with open(args.input, "r") as file:
            for line in file:
                line = line.strip().replace('"', "")
                rows.append(line.split(","))

        header = rows[0]
        data = rows[1:]

        df = pd.DataFrame(data, columns=header)

    if "close" not in df.columns:
        raise ValueError("Required column 'close' is missing.")

    numeric_cols = [
        "open",
        "high",
        "low",
        "close",
        "volume_btc",
        "volume_usd"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    logging.info(f"Rows Loaded : {len(df)}")

    # -----------------------------
    # Rolling Mean
    # -----------------------------
    logging.info("Calculating rolling mean...")

    df["rolling_mean"] = (
        df["close"]
        .rolling(window=config["window"])
        .mean()
    )

    # -----------------------------
    # Signal
    # -----------------------------
    logging.info("Generating trading signal...")

    df["signal"] = (
        df["close"] > df["rolling_mean"]
    ).astype(int)

        # -----------------------------
    # Metrics
    # -----------------------------
    latency_ms = int((time.time() - start_time) * 1000)

    metrics = {
        "version": config["version"],
        "rows_processed": int(len(df)),
        "metric": "signal_rate",
        "value": round(float(df["signal"].mean()), 4),
        "latency_ms": latency_ms,
        "seed": config["seed"],
        "status": "success"
    }

    # -----------------------------
    # Save metrics.json
    # -----------------------------
    with open(args.output, "w") as f:
        json.dump(metrics, f, indent=4)

    # -----------------------------
    # Logging Summary
    # -----------------------------
    logging.info("Rolling mean calculated successfully")
    logging.info("Signal generation completed")
    logging.info(f"Rows Processed : {metrics['rows_processed']}")
    logging.info(f"Signal Rate : {metrics['value']}")
    logging.info(f"Latency (ms) : {metrics['latency_ms']}")
    logging.info("Job completed successfully")
    logging.info("========== Job Finished ==========")

    # Print metrics to stdout
    print(json.dumps(metrics, indent=4))

    sys.exit(0)

except Exception as e:

    logging.exception("Job failed")

    # Try to get version from config if available
    version = "v1"
    try:
        version = config.get("version", "v1")
    except Exception:
        pass

    error_metrics = {
        "version": version,
        "status": "error",
        "error_message": str(e)
    }

    # Always write metrics.json even on failure
    try:
        with open(args.output, "w") as f:
            json.dump(error_metrics, f, indent=4)
    except Exception:
        pass

    print(json.dumps(error_metrics, indent=4))

    sys.exit(1)
