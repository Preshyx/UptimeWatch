# UptimeWatch: Website Uptime Monitor

[![UptimeWatch Tests](https://github.com/Preshyx/UptimeWatch/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/Preshyx/UptimeWatch/actions/workflows/test.yml)

A Python-based website monitoring tool that checks whether websites are UP or DOWN and records their status codes, response times and check history.

## Features

- Monitors multiple websites.
- Reports HTTP status codes.
- Measures response time in milliseconds.
- Handles connection errors and timeouts.
- Saves timestamped results in JSON format.
- Preserves previous monitoring results.
- Supports environment variable configuration.
- Runs inside a Docker container.
- Supports persistent storage using Docker volumes.
- Automated tests using pytest.
- Ruff linting for code quality.
- GitHub Actions CI on every push and pull request.
- Scheduled website monitoring every 30 minutes.
- Automatically commits monitoring results back to GitHub.
- Supports manual monitoring through GitHub Actions.

## Requirements

- Python 3.12
- Docker
- Git
- pytest
- Ruff

## Installation

Clone the repository:

```bash
git clone https://github.com/Preshyx/UptimeWatch.git
cd UptimeWatch
```

Install dependencies:

```bash
pip install -r requirements.txt
pip install pytest ruff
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

## Automated Testing

Run Ruff:

```bash
ruff check .
```

Run the tests:

```bash
pytest -v
```

Tests cover:

- Website UP responses.
- Invalid URL handling and DOWN responses.
- Reading website lists while skipping blank lines.
- Appending new monitoring results to history.

## GitHub Actions

UptimeWatch uses two GitHub Actions workflows.

### Automated Tests

The `test.yml` workflow automatically runs Ruff and pytest on every push and pull request to the main branch.

### Scheduled Monitoring

The `monitor.yml` workflow:

- Runs every 30 minutes.
- Supports manual execution using `workflow_dispatch`.
- Checks all websites listed in `sites.txt`.
- Saves monitoring results to `results/history.json`.
- Automatically commits updated results to the repository.
- Preserves results when websites are DOWN.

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

- `0`: All websites are UP.
- `1`: At least one website is DOWN.
- `2`: Application or file-handling error.

## Author

Preshyx

## Internship

This project was built during the remote [DevOps internship](https://www.skill-me-intern.in/internships/devops?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe DevOps internship](https://img.shields.io/static/v1?label=SkillMe&message=DevOps%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=3569)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=3569
