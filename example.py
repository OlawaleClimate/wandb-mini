import math
import wandb_mini

run = wandb_mini.init(
    project="demo",
    name="sgd-baseline",
    config={"lr": 0.01, "epochs": 20, "optimizer": "sgd"},
)

for epoch in range(20):
    loss = math.exp(-0.15 * epoch) + 0.05 * (epoch % 3)
    acc = 1 - loss / 2
    wandb_mini.log({"loss": round(loss, 4), "accuracy": round(acc, 4)})
    print(f"epoch {epoch:2d}  loss={loss:.4f}  accuracy={acc:.4f}")

wandb_mini.finish()
print("\nNow run: python -m wandb_mini.server")
