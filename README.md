# UptimeWatch: Website Uptime Monitor

A Python-based website monitoring tool that checks whether websites are UP or DOWN and records their status codes, response times and check history.

## Features

- Monitors multiple websites automatically.
- Reports HTTP status codes.
- Measures response time in milliseconds.
- Handles connection errors and timeouts.
- Saves timestamped results in JSON format.
- Preserves previous monitoring results.
- Supports environment variable configuration.
- Runs inside a Docker container.
- Supports persistent storage using Docker volumes.

## Requirements

- Python 3
- Docker
- Git

## Installation

Clone the repository:

```bash
git clone https://github.com/Preshyx/UptimeWatch.git
cd UptimeWatch
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage Without Docker

Add website URLs to `sites.txt`, one URL per line.

Run the checker:

```bash
python check.py
```

Display results in JSON:

```bash
python check.py --json
```

## Docker Usage

### Build the Docker image

```bash
docker build -t uptimewatch .
```

### Run the container

```bash
docker run --rm uptimewatch
```

### Save results using a volume

```bash
mkdir -p results
docker run --rm -v "$(pwd)/results:/app/results" uptimewatch
```

Results are saved in `results/history.json` on your machine and remain available between container runs.

### Configure environment variables

Change the timeout without rebuilding:

```bash
docker run --rm -e TIMEOUT=2 -v "$(pwd)/results:/app/results" uptimewatch
```

Available environment variables:

| Variable | Default | Purpose |
|---|---|---|
| TIMEOUT | 5 | Request timeout in seconds |
| SITES_FILE | sites.txt | Website list path |
| RESULTS_FILE | results/history.json | History file path |

## Results History

Each website check records:

- Timestamp
- Website URL
- UP or DOWN status
- HTTP status code
- Response time in milliseconds
- Error information, if applicable

Previous records are preserved when new checks are performed.

## Exit Codes

- 0: All websites are UP.
- 1: At least one website is DOWN.

## Author

Preshyx