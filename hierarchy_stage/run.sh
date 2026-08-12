#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd "$(dirname "$0")" && pwd)
RECT_BIN=${RECT_BIN:-$HOME/new_rect/rect/build/rect}
INTERPOLATION_BIN=${INTERPOLATION_BIN:-$HOME/new_rect/rect/build/interpolation}
cd "$ROOT"

python3 create_conf.py
mkdir -p interpolation

interpolation=curve2curve "$INTERPOLATION_BIN" interpolation_cfg/coarse_patch.cfg
interpolation=curve2curve "$INTERPOLATION_BIN" interpolation_cfg/patch_coarse.cfg
interpolation=curve2curve "$INTERPOLATION_BIN" interpolation_cfg/patch_receivers.cfg
interpolation=curve2curve "$INTERPOLATION_BIN" interpolation_cfg/coarse_receivers.cfg

RUN_DIR=${1:-output}
TIMING_RUNS=${2:-3}
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-1}
for config in rect rect_no_tr rect_no_patch; do
    rm -rf "$RUN_DIR/$config"
    mkdir -p "$RUN_DIR/$config/vtk" "$RUN_DIR/$config/receivers"
    sed "s#output/$config/#$RUN_DIR/$config/#g" "$config.conf" > "$config.run.conf"
    : > "$RUN_DIR/${config}_time.txt"
    for ((run = 1; run <= TIMING_RUNS; run++)); do
        { time "$RECT_BIN" "$config.run.conf"; } \
            2>> "$RUN_DIR/${config}_time.txt"
    done
done
