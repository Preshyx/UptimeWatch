import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

HISTORY_FILE = Path(os.getenv("HISTORY_FILE", "results/history.json"))
DOCS_OUTPUT_FILE = Path(os.getenv("STATUS_PAGE_OUTPUT", "docs/index.html"))
SITE_OUTPUT_FILE = Path(os.getenv("STATUS_PAGE_SITE_OUTPUT", "site/index.html"))


def load_history(history_file):
    file_path = Path(history_file) if history_file else HISTORY_FILE

    if not file_path.exists():
        return []

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            history = json.load(file)

        if not isinstance(history, list):
            return []

        return history

    except (json.JSONDecodeError, OSError):
        return []


def get_latest_status(history):
    latest = {}

    for record in history:
        website = record.get("website")
        if not website:
            continue

        timestamp = record.get("time", "")

        if website not in latest or timestamp > latest[website].get("time", ""):
            latest[website] = record

    return latest


def get_statuses_in_window(history, website, hours=24):
    cutoff = datetime.now(UTC) - timedelta(hours=hours)

    return [
        record
        for record in history
        if record.get("website") == website
        and record.get("time", "")
        and datetime.fromisoformat(record.get("time", "")) >= cutoff
    ]


def calculate_uptime_percentage(history, website, hours=24):
    window = get_statuses_in_window(history, website, hours)

    if not window:
        return None

    up_count = sum(
        1 for record in window
        if record.get("status") == "UP"
    )

    return round((up_count / len(window)) * 100, 2)


def calculate_overall_uptime_percentage(history, hours=24):
    now = datetime.now(UTC)
    cutoff = now - timedelta(hours=hours)

    window = [
        record
        for record in history
        if record.get("time", "")
        and datetime.fromisoformat(record.get("time", "")) >= cutoff
    ]

    if not window:
        return None

    up_count = sum(
        1 for record in window
        if record.get("status") == "UP"
    )

    return round((up_count / len(window)) * 100, 2)


def generate_html(latest_status, history):
    total = len(latest_status)
    up_count = sum(
        1 for record in latest_status.values()
        if record.get("status") == "UP"
    )
    down_count = total - up_count

    overall_uptime = calculate_overall_uptime_percentage(history)

    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")

    rows = ""

    for website in sorted(latest_status.keys()):
        record = latest_status[website]
        status = record.get("status", "UNKNOWN")
        status_code = record.get("status_code", "N/A")
        response_time = record.get("response_time_ms", "N/A")
        error = record.get("error")
        uptime_pct = calculate_uptime_percentage(history, website)

        status_class = "status-up" if status == "UP" else "status-down"

        error_html = ""
        if error:
            error_html = f'<br><small class="error">{error}</small>'

        uptime_html = (
            f"{uptime_pct}% (24h sample)"
            if uptime_pct is not None
            else "N/A"
        )

        rows += f"""
        <tr>
            <td>{website}</td>
            <td class="{status_class}">{status}</td>
            <td>{status_code}</td>
            <td>{response_time} ms</td>
            <td>{uptime_html}</td>
            <td>{record.get("time", "N/A")}</td>
            <td>{error_html}</td>
        </tr>
        """

    overall_html = (
        f"{overall_uptime}%"
        if overall_uptime is not None
        else "N/A"
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>UptimeWatch Status Page</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1000px;
            margin: 0 auto;
            padding: 2rem;
            background-color: #f8f9fa;
        }}
        h1 {{
            color: #333;
            border-bottom: 2px solid #333;
            padding-bottom: 0.5rem;
        }}
        .summary {{
            display: flex;
            gap: 1rem;
            margin-bottom: 2rem;
        }}
        .stat-card {{
            background: white;
            padding: 1.5rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            flex: 1;
        }}
        .stat-card h2 {{
            margin: 0;
            font-size: 2rem;
        }}
        .stat-card p {{
            margin: 0.5rem 0 0;
            color: #666;
        }}
        .stat-up {{ color: #28a745; }}
        .stat-down {{ color: #dc3545; }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        th, td {{
            padding: 1rem;
            text-align: left;
            border-bottom: 1px solid #eaeaea;
        }}
        th {{
            background-color: #f1f1f1;
            font-weight: 600;
            color: #333;
        }}
        tr:last-child td {{
            border-bottom: none;
        }}
        .status-up {{
            color: #28a745;
            font-weight: 600;
        }}
        .status-down {{
            color: #dc3545;
            font-weight: 600;
        }}
        .error {{
            color: #dc3545;
        }}
        .last-updated {{
            margin-top: 1.5rem;
            color: #666;
            font-size: 0.9rem;
        }}
        .uptime-note {{
            margin-top: 1rem;
            font-size: 0.85rem;
            color: #666;
            font-style: italic;
        }}
    </style>
</head>
<body>
    <h1>UptimeWatch Status Page</h1>

    <div class="summary">
        <div class="stat-card">
            <h2>{total}</h2>
            <p>Websites Monitored</p>
        </div>
        <div class="stat-card">
            <h2 class="stat-up">{up_count}</h2>
            <p>Websites UP</p>
        </div>
        <div class="stat-card">
            <h2 class="stat-down">{down_count}</h2>
            <p>Websites DOWN</p>
        </div>
        <div class="stat-card">
            <h2>{overall_html}</h2>
            <p>Overall 24h Uptime</p>
        </div>
    </div>

    <table>
        <thead>
            <tr>
                <th>Website</th>
                <th>Status</th>
                <th>Status Code</th>
                <th>Response Time</th>
                <th>24h Uptime</th>
                <th>Last Checked</th>
                <th>Error</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>

    <div class="last-updated">
        Last updated: {now}
    </div>

    <div class="uptime-note">
        24h uptime is a sample-based estimate derived from available monitoring records within the last 24 hours.
    </div>
</body>
</html>
"""

    return html


def write_status_page(html, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(html)

    print(f"Status page generated: {output_path}")


def main():
    history = load_history(HISTORY_FILE)
    latest_status = get_latest_status(history)
    html = generate_html(latest_status, history)

    write_status_page(html, DOCS_OUTPUT_FILE)
    write_status_page(html, SITE_OUTPUT_FILE)


if __name__ == "__main__":
    main()
