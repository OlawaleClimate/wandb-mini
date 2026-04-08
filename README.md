# wandb-mini

A minimal local experiment tracker inspired by [Weights & Biases](https://wandb.ai).

Logs metrics to disk and serves a local dashboard with charts.

## Install

```bash
pip install -e .
```

## Usage

```python
import wandb_mini

run = wandb_mini.init(
    project="my-project",
    name="run-1",
    config={"lr": 0.01, "epochs": 10},
)

for epoch in range(10):
    wandb_mini.log({"loss": 0.9 ** epoch, "accuracy": 1 - 0.9 ** epoch})

wandb_mini.finish()
```

## Dashboard

```bash
python -m wandb_mini.server
# or
wandb-mini
```

Then open http://localhost:7800

## Data storage

Runs are saved to `~/.wandb_mini/runs/<project>/<run_id>/`:

- `meta.json` — run metadata and config
- `history.jsonl` — logged metrics (one JSON object per step)
- `summary.json` — final summary written on `finish()`

## API

| Function | Description |
|---|---|
| `wandb_mini.init(project, name, config)` | Start a new run |
| `wandb_mini.log({"metric": value})` | Log metrics for the current step |
| `wandb_mini.finish()` | End the current run |
| `wandb_mini.get_run()` | Get the active `Run` object |
