"""Minimal local dashboard server."""
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

RUNS_DIR = Path.home() / ".wandb_mini" / "runs"
PORT = 7800

def _load_runs():
    runs = []
    if not RUNS_DIR.exists():
        return runs
    for meta_file in sorted(RUNS_DIR.glob("*/*/meta.json")):
        try:
            meta = json.loads(meta_file.read_text())
            run_dir = meta_file.parent
            history = []
            hist_file = run_dir / "history.jsonl"
            if hist_file.exists():
                for line in hist_file.read_text().splitlines():
                    if line.strip():
                        history.append(json.loads(line))
            meta["history"] = history
            runs.append(meta)
        except Exception:
            pass
    return runs

def _render_index(runs):
    if not runs:
        body = "<p>No runs yet. Run your training script first.</p>"
    else:
        rows = ""
        for r in runs:
            steps = len(r.get("history", []))
            rows += (
                f"<tr>"
                f"<td><a href='/run?id={r['id']}&project={r['project']}'>"
                f"{r['name']}</a></td>"
                f"<td>{r['project']}</td>"
                f"<td>{r['id']}</td>"
                f"<td>{steps}</td>"
                f"</tr>\n"
            )
        body = f"""
        <table border='1' cellpadding='6' cellspacing='0'>
          <thead>
            <tr>
              <th>Name</th><th>Project</th><th>ID</th><th>Steps</th>
            </tr>
          </thead>
          <tbody>{rows}</tbody>
        </table>
        """
    return f"""<!DOCTYPE html>
<html>
<head>
  <title>wandb-mini</title>
  <style>
    body {{ font-family: sans-serif; padding: 2rem; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th {{ background: #f0f0f0; }}
    a {{ color: #1a73e8; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <h1>wandb-mini dashboard</h1>
  {body}
</body>
</html>"""

def _render_run(run_id, project):
    runs = _load_runs()
    run = next(
        (r for r in runs if r["id"] == run_id and r["project"] == project), None
    )
    if run is None:
        return "<h1>Run not found</h1>", 404

    history = run.get("history", [])
    if not history:
        charts = "<p>No metrics logged yet.</p>"
    else:
        metric_keys = [k for k in history[0] if k not in ("step", "timestamp")]
        charts = ""
        for key in metric_keys:
            labels = [str(h["step"]) for h in history if key in h]
            values = [h[key] for h in history if key in h]
            chart_id = f"chart_{key}"
            charts += f"""
            <h3>{key}</h3>
            <canvas id="{chart_id}" width="700" height="300"></canvas>
            <script>
              new Chart(document.getElementById('{chart_id}'), {{
                type: 'line',
                data: {{
                  labels: {json.dumps(labels)},
                  datasets: [{
                    label: '{key}',
                    data: {json.dumps(values)},
                    borderColor: '#1a73e8',
                    backgroundColor: 'rgba(26,115,232,0.1)',
                    fill: true,
                    tension: 0.3,
                    pointRadius: 3,
                  }}]
                }},
                options: {{
                  responsive: false,
                  plugins: {{ legend: {{ display: false }} }},
                  scales: {{
                    x: {{ title: {{ display: true, text: 'step' }} }},
                    y: {{ title: {{ display: true, text: '{key}' }} }}
                  }}
                }}
              }});
            </script>
            """

    config_rows = "".join(
        f"<tr><td>{k}</td><td>{v}</td></tr>"
        for k, v in run.get("config", {}).items()
    )
    config_table = (
        f"<table border='1' cellpadding='4'><tr><th>Key</th><th>Value</th></tr>"
        f"{config_rows}</table>"
        if config_rows
        else "<p>No config.</p>"
    )

    html = f"""<!DOCTYPE html>
<html>
<head>
  <title>{run['name']} - wandb-mini</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    body {{ font-family: sans-serif; padding: 2rem; }}
    canvas {{ margin-bottom: 2rem; border: 1px solid #ddd; }}
    table {{ border-collapse: collapse; }}
    th {{ background: #f0f0f0; }}
    a {{ color: #1a73e8; text-decoration: none; }}
  </style>
</head>
<body>
  <p><a href="/">← All runs</a></p>
  <h1>{run['name']}</h1>
  <p><strong>Project:</strong> {run['project']} &nbsp;
     <strong>ID:</strong> {run['id']}</p>
  <h2>Config</h2>
  {config_table}
  <h2>Metrics</h2>
  {charts}
</body>
</html>"""
    return html, 200


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):  # silence default logs
        pass

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)

        if parsed.path == "/":
            runs = _load_runs()
            body = _render_index(runs)
            code = 200
        elif parsed.path == "/run":
            run_id = qs.get("id", [None])[0]
            project = qs.get("project", [None])[0]
            if not run_id or not project:
                body, code = "<h1>Bad request</h1>", 400
            else:
                body, code = _render_run(run_id, project)
        elif parsed.path == "/api/runs":
            runs = _load_runs()
            body = json.dumps(runs, indent=2)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body.encode())
            return
        else:
            body, code = "<h1>Not found</h1>", 404

        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())


def run_server(port: int = PORT):
    server = HTTPServer("")
    print(f"[wandb-mini] Dashboard running at http://localhost:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[wandb-mini] Server stopped.")


if __name__ == "__main__":
    run_server()
