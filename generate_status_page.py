import json
import os
from datetime import UTC, datetime
from pathlib import Path

HISTORY_FILE = Path(os.getenv("HISTORY_FILE", "results/history.json"))
OUTPUT_FILE = Path(os.getenv("STATUS_PAGE_OUTPUT", "docs/index.html"))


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


def generate_html(latest_status):
    total = len(latest_status)
    up_count = sum(
        1 for record in latest_status.values()
        if record.get("status") == "UP"
    )
    down_count = total - up_count

    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")

    rows = ""

    for website in sorted(latest_status.keys()):
        record = latest_status[website]
        status = record.get("status", "UNKNOWN")
        status_code = record.get("status_code", "N/A")
        response_time = record.get("response_time_ms", "N/A")
        error = record.get("error")

        status_class = "status-up" if status == "UP" else "status-down"

        error_html = ""
        if error:
            error_html = f'<br><small class="error">{error}</small>'

        rows += f"""
        <tr>
            <td>{website}</td>
            <td class="{status_class}">{status}</td>
            <td>{status_code}</td>
            <td>{response_time} ms</td>
            <td>{record.get("time", "N/A")}</td>
            <td>{error_html}</td>
        </tr>
        """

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
    </div>

    <table>
        <thead>
            <tr>
                <th>Website</th>
                <th>Status</th>
                <th>Status Code</th>
                <th>Response Time</th>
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
</body>
</html>
"""

    return html


def main():
    history = load_history(HISTORY_FILE)
    latest_status = get_latest_status(history)
    html = generate_html(latest_status)

    output_path = Path(OUTPUT_FILE)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(html)

    print(f"Status page generated: {output_path}")


if __name__ == "__main__":
    main()
