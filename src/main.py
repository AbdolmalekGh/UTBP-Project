"""Explicit 2D heat-diffusion solver and four assignment experiments."""
from __future__ import annotations
import argparse, csv, time
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

AMBIENT, HOT = 20.0, 100.0
BASE_GRID, BASE_HOT, BASE_LAMBDA, BASE_STEPS = 50, 5, 0.20, 500
MAX_LAMBDA = 0.25

def validate(size: int, hot: int, lam: float, steps: int) -> None:
    if size < 3 or not 1 <= hot <= size - 2:
        raise ValueError("Hot square must fit inside a grid of size >= 3.")
    if not 0.0 < lam <= MAX_LAMBDA:
        raise ValueError("lambda must satisfy 0 < lambda <= 0.25.")
    if steps < 1:
        raise ValueError("steps must be positive.")

def initial_grid(size: int = BASE_GRID, hot: int = BASE_HOT) -> np.ndarray:
    validate(size, hot, BASE_LAMBDA, 1)
    grid = np.full((size, size), AMBIENT, dtype=np.float64)
    start = size // 2 - hot // 2
    grid[start:start + hot, start:start + hot] = HOT
    return grid

def heat_step(grid: np.ndarray, lam: float = BASE_LAMBDA) -> np.ndarray:
    if grid.ndim != 2 or grid.shape[0] != grid.shape[1] or grid.shape[0] < 3:
        raise ValueError("grid must be a square 2D array with size >= 3.")
    if not 0.0 < lam <= MAX_LAMBDA:
        raise ValueError("lambda must satisfy 0 < lambda <= 0.25.")
    nxt = grid.copy()
    center = grid[1:-1, 1:-1]
    laplacian = (grid[:-2, 1:-1] + grid[2:, 1:-1]
                 + grid[1:-1, :-2] + grid[1:-1, 2:] - 4 * center)
    nxt[1:-1, 1:-1] = center + lam * laplacian
    nxt[[0, -1], :] = AMBIENT
    nxt[:, [0, -1]] = AMBIENT
    return nxt

def simulate(grid: np.ndarray, lam: float, steps: int,
             checkpoints: tuple[int, ...] = ()) -> tuple[np.ndarray, dict[int, np.ndarray]]:
    if steps < 0 or not 0.0 < lam <= MAX_LAMBDA:
        raise ValueError("steps must be non-negative and 0 < lambda <= 0.25.")
    current = np.asarray(grid, dtype=np.float64).copy()
    wanted, saved = set(checkpoints), {}
    if 0 in wanted:
        saved[0] = current.copy()
    for n in range(1, steps + 1):
        current = heat_step(current, lam)
        if n in wanted:
            saved[n] = current.copy()
    return current, saved

def summarize(grid: np.ndarray) -> dict[str, float]:
    return {"minimum_c": float(grid.min()), "maximum_c": float(grid.max()),
            "mean_c": float(grid.mean())}

def write_csv(path: Path, rows: list[dict[str, float]]) -> None:
    if rows:
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

def draw(axis, grid: np.ndarray, title: str) -> None:
    axis.imshow(grid, cmap="turbo", vmin=AMBIENT, vmax=HOT, origin="upper")
    axis.set_title(title)
    axis.set_xlabel("Column")
    axis.set_ylabel("Row")

def experiment_1(out: Path, steps: int, lam: float) -> list[dict[str, float]]:
    marks = [n for n in (1, 100, 300, 500) if n <= steps]
    _, frames = simulate(initial_grid(), lam, steps, tuple(marks))
    fig, axes = plt.subplots(2, 2, figsize=(9, 8))
    rows = []
    for ax, n in zip(axes.flat, marks):
        draw(ax, frames[n], f"Time step {n}")
        rows.append({"step": float(n), **summarize(frames[n])})
    fig.suptitle("Experiment 1 — Effect of time")
    fig.tight_layout()
    fig.savefig(out / "experiment_1.png", dpi=140)
    plt.close(fig)
    return rows

def experiment_2(out: Path, steps: int) -> list[dict[str, float]]:
    values = [0.05, 0.10, 0.20, 0.24]
    fig, axes = plt.subplots(1, 4, figsize=(15, 4))
    rows = []
    for ax, lam in zip(axes, values):
        final, _ = simulate(initial_grid(), lam, steps)
        draw(ax, final, f"lambda = {lam:.2f}")
        rows.append({"lambda": lam, **summarize(final)})
    fig.suptitle(f"Experiment 2 — Effect of lambda after {steps} steps")
    fig.tight_layout()
    fig.savefig(out / "experiment_2.png", dpi=140)
    plt.close(fig)
    return rows

def experiment_3(out: Path, steps: int, lam: float) -> list[dict[str, float]]:
    values = [3, 5, 9]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    rows = []
    for ax, hot in zip(axes, values):
        final, _ = simulate(initial_grid(hot=hot), lam, steps)
        draw(ax, final, f"Hot region {hot} x {hot}")
        rows.append({"hot_size": float(hot), **summarize(final)})
    fig.suptitle(f"Experiment 3 — Hot-region size after {steps} steps")
    fig.tight_layout()
    fig.savefig(out / "experiment_3.png", dpi=140)
    plt.close(fig)
    return rows

def experiment_4(out: Path, steps: int, lam: float) -> list[dict[str, float]]:
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    rows = []
    for ax, size in zip(axes, [30, 50]):
        start = initial_grid(size, 5)
        t0 = time.perf_counter()
        final, _ = simulate(start, lam, steps)
        elapsed = time.perf_counter() - t0
        draw(ax, final, f"Grid {size} x {size}")
        rows.append({"grid_size": float(size), "runtime_seconds": elapsed, **summarize(final)})
    fig.suptitle(f"Experiment 4 — Grid dimensions after {steps} steps")
    fig.tight_layout()
    fig.savefig(out / "experiment_4.png", dpi=140)
    plt.close(fig)
    return rows

def run_all(out: Path, steps: int = BASE_STEPS,
            lam: float = BASE_LAMBDA) -> dict[str, list[dict[str, float]]]:
    if steps < 500:
        raise ValueError("The four required experiments need at least 500 steps.")
    validate(BASE_GRID, BASE_HOT, lam, steps)
    out.mkdir(parents=True, exist_ok=True)
    results = {
        "experiment_1": experiment_1(out, steps, lam),
        "experiment_2": experiment_2(out, steps),
        "experiment_3": experiment_3(out, steps, lam),
        "experiment_4": experiment_4(out, steps, lam),
    }
    for name, rows in results.items():
        write_csv(out / f"{name}_data.csv", rows)
    return results

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", choices=["all", "1", "2", "3", "4"], default="all")
    parser.add_argument("--steps", type=int, default=BASE_STEPS)
    parser.add_argument("--lambda-value", type=float, default=BASE_LAMBDA)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    validate(BASE_GRID, BASE_HOT, args.lambda_value, args.steps)
    if args.experiment == "all":
        results = run_all(args.output, args.steps, args.lambda_value)
    else:
        args.output.mkdir(parents=True, exist_ok=True)
        runners = {
            "1": lambda: experiment_1(args.output, args.steps, args.lambda_value),
            "2": lambda: experiment_2(args.output, args.steps),
            "3": lambda: experiment_3(args.output, args.steps, args.lambda_value),
            "4": lambda: experiment_4(args.output, args.steps, args.lambda_value),
        }
        rows = runners[args.experiment]()
        write_csv(args.output / f"experiment_{args.experiment}_data.csv", rows)
        results = {args.experiment: rows}
    print(f"Completed {len(results)} experiment(s); output: {args.output.resolve()}")

if __name__ == "__main__":
    main()
