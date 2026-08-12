# Rectangular hierarchy test

This project compares three configurations on a rectangular domain:

- `rect.conf`: fine patch at every `dt/2` step; coarse grid uses `timeRefinement = 2`.
- `rect_no_tr.conf`: the same coarse grid and patch without temporal refinement.
- `rect_no_patch.conf`: coarse grid only.

Edit `params.json` to configure the fixed physical domain, patch, material, duration, receivers, and output cadence. At the default `h=1000`, the coarse grid is `101 x 101`, or 10,201 nodes.

Generate configs without running:

```bash
python3 create_conf.py
```

Generate interpolation maps and run all configurations:

```bash
./run.sh
```

Run a resolution sweep and create seismogram, absolute-error, and timing plots:

```bash
python3 run_project.py --h 2000 1600 1250 1000 --reference-h 1000
```

Results are archived under `data/<h>/`; plots are written under `png/`.
Each configuration is timed three times with one OpenMP thread, and the timing
plot uses the median. Change this with `--timing-runs N` or `OMP_NUM_THREADS`.

Regenerate every plot from completed calculations without rerunning the solver:

```bash
python3 run_project.py --plot-only
```

Manage IDE runs directly near the top of `run_project.py`:

```python
H_ARR = [2000, 1600, 1250, 1000, 500]
PLOT_H = [2000, 1000, 500]
REFERENCE_H = 500
PLOT_ONLY = True
```

`H_ARR` controls calculations, while `PLOT_H` controls exactly which existing
resolutions are plotted. Set `PLOT_ONLY = False` to perform calculations.

Completed resolutions are discovered from `data/`, and the finest one is used
as the reference. Use `--h ...` or `--reference-h ...` only to override that.

Set `RECT_BIN` and `INTERPOLATION_BIN` to override the default executables under `~/new_rect/rect/build`.
