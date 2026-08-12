import argparse
import json
import shutil
import subprocess
from pathlib import Path

from plot_utils import plot_err, plot_seismogram, plot_time, process_receivers


ROOT = Path(__file__).resolve().parent

# Manage calculations and plotting directly here.
H_ARR = [2000, 1600, 1250, 1000, 500]
PLOT_H = [2000, 1600, 1250, 1000, 500]
REFERENCE_H = 500
PLOT_ONLY = True


def normalize_h(value):
    return int(value) if float(value).is_integer() else float(value)


def discover_completed_runs():
    required = [
        "params.json",
        "rect_vx.txt",
        "rect_no_patch_vx.txt",
        "rect_no_tr_vx.txt",
        "rect_time.txt",
        "rect_no_patch_time.txt",
        "rect_no_tr_time.txt",
    ]
    completed = []
    data_dir = ROOT / "data"
    if not data_dir.exists():
        return completed
    for path in data_dir.iterdir():
        try:
            h = normalize_h(float(path.name))
        except ValueError:
            continue
        files = [path / name for name in required]
        if path.is_dir() and all(file.is_file() and file.stat().st_size > 0 for file in files):
            completed.append(h)
    return sorted(completed)


def set_spacing(h):
    path = ROOT / "params.json"
    params = json.loads(path.read_text())
    params["spacing"] = h
    params["dt_coarse"] = params["cfl"] * h / params["c_p"]
    params["dt_fine"] = params["dt_coarse"] / params["refinement"]
    path.write_text(json.dumps(params, indent=2) + "\n")
    return params


def run_case(h, timing_runs):
    params = set_spacing(h)
    run_dir = ROOT / "data" / str(h)
    subprocess.run(
        ["bash", "run.sh", str(run_dir), str(timing_runs)],
        cwd=ROOT,
        check=True,
    )
    shutil.copy2(ROOT / "params.json", run_dir / "params.json")
    process_receivers(h)
    plot_seismogram(h)
    print(f"completed h={h}, coarse dt={params['dt_coarse']}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--timing-runs", type=int, default=3)
    args = parser.parse_args()
    h_values = [normalize_h(h) for h in (PLOT_H if PLOT_ONLY else H_ARR)]
    reference_h = normalize_h(REFERENCE_H)
    if PLOT_ONLY:
        available = discover_completed_runs()
        missing = sorted(set(h_values) - set(available))
        if missing:
            parser.error(f"PLOT_H contains incomplete or missing runs: {missing}")
    if reference_h not in discover_completed_runs():
        parser.error(f"reference h={reference_h} is not a completed run")
    if args.timing_runs < 1:
        parser.error("--timing-runs must be at least 1")
    if not PLOT_ONLY:
        for h in h_values:
            run_case(h, args.timing_runs)
    else:
        for h in h_values:
            plot_seismogram(h)
    plot_err(h_values, reference_h)
    plot_time(h_values)


if __name__ == "__main__":
    main()
