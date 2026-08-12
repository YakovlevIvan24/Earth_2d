import json
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
VARIANTS = {
    "rect": "r-",
    "rect_no_patch": "b-",
    "rect_no_tr": "g-",
}


def process_receivers(h):
    run_dir = ROOT / "data" / str(h)
    params = json.loads((run_dir / "params.json").read_text())
    steps = {
        "rect": params["dt_fine"],
        "rect_no_patch": params["dt_coarse"],
        "rect_no_tr": params["dt_coarse"],
    }
    for variant, dt in steps.items():
        files = sorted((run_dir / variant / "receivers").glob("vx_*.txt"))
        if not files:
            raise FileNotFoundError(f"no receiver files for {variant}, h={h}")
        rows = []
        for path in files:
            step = int(path.stem.rsplit("_", 1)[1])
            values = np.loadtxt(path, ndmin=1)
            rows.append([step * dt, *values])
        columns = ["#T", *[f"R{i + 1}" for i in range(len(rows[0]) - 1)]]
        pd.DataFrame(rows, columns=columns).to_csv(
            run_dir / f"{variant}_vx.txt", sep=" ", index=False
        )


def plot_seismogram(h):
    run_dir = ROOT / "data" / str(h)
    frames = {
        name: pd.read_csv(run_dir / f"{name}_vx.txt", sep=r"\s+")
        for name in VARIANTS
    }
    receivers = list(frames["rect"].columns[1:])
    amplitude = np.quantile(np.abs(np.concatenate([
        frame[receivers].to_numpy().ravel() for frame in frames.values()
    ])), 0.995)
    scale = 0.4 / amplitude if amplitude else 1.0
    fig, ax = plt.subplots(figsize=(15, 8))
    labels = {"rect": "patch", "rect_no_patch": "no patch", "rect_no_tr": "no time ref"}
    for name, style in VARIANTS.items():
        color = style[0]
        ax.plot([], [], color=color, label=labels[name])
        frame = frames[name]
        for index, receiver in enumerate(receivers, start=1):
            time = frame["#T"].to_numpy()
            values = frame[receiver].to_numpy()
            ax.plot(time, scale * values + index, color=color)
    ax.set(xlabel="Time, s", ylabel="Receiver id")
    ax.set_yticks(range(1, len(receivers) + 1), receivers)
    ax.grid(True, alpha=0.3)
    ax.legend()
    output = ROOT / "png" / str(h)
    output.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output / "seismogram.png", dpi=200)
    plt.close(fig)


def plot_err(h_values, reference_h):
    reference_file = ROOT / "data" / str(reference_h) / "rect_no_tr_vx.txt"
    reference = pd.read_csv(reference_file, sep=r"\s+")
    receiver = reference.columns[1]
    reference_time = reference["#T"].to_numpy()
    reference_values = reference[receiver].to_numpy()
    h_values = sorted(h_values)
    errors = {name: [] for name in VARIANTS}
    for h in h_values:
        for name in VARIANTS:
            data = pd.read_csv(ROOT / "data" / str(h) / f"{name}_vx.txt", sep=r"\s+")
            time = data["#T"].to_numpy()
            values = data[receiver].to_numpy()
            expected = np.interp(time, reference_time, reference_values)
            errors[name].append(np.sqrt(np.mean(np.diff(time))) * np.linalg.norm(values - expected))
    (ROOT / "png").mkdir(exist_ok=True)
    fig, ax = plt.subplots()
    for name, style in VARIANTS.items():
        ax.plot(h_values, errors[name], style + "o", label=name)
    ax.set(xlabel="h, m", ylabel="L2 error", yscale="log")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(ROOT / "png" / "error.png", dpi=200)
    plt.close(fig)
    return errors


def plot_time(h_values):
    h_values = sorted(h_values)
    times = {name: [] for name in VARIANTS}
    for h in h_values:
        for name in VARIANTS:
            text = (ROOT / "data" / str(h) / f"{name}_time.txt").read_text()
            matches = re.findall(r"real\s+(?:(\d+)m)?([\d.]+)s", text)
            if not matches:
                raise ValueError(f"cannot parse runtime for {name}, h={h}")
            samples = [
                60 * int(minutes or 0) + float(seconds)
                for minutes, seconds in matches
            ]
            times[name].append(float(np.median(samples)))
    (ROOT / "png").mkdir(exist_ok=True)
    fig, ax = plt.subplots()
    for name, style in VARIANTS.items():
        ax.plot(h_values, times[name], style + "o", label=name)
    ax.set(xlabel="h, m", ylabel="real time, s", yscale="log")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(ROOT / "png" / "time.png", dpi=200)
    plt.close(fig)
    return times
