#!/bin/bash
# Объединяет данные SPECFEM2D по ресиверам
# Радиальные ресиверы (AA.S0001-AA.S0010) -> specfem_vx_rad.txt, specfem_vz_rad.txt
# Остальные ресиверы (AA.S0011-AA.S0018) -> specfem_vx.txt, specfem_vz.txt

out_vx_rad="specfem_A_vx.txt"
out_vz_rad="specfem_A_vz.txt"
out_vx_other="specfem_vx.txt"
out_vz_other="specfem_vz.txt"

dt=-0.00

# Название ресивера может поменяться из-за изменения dt
seismogram=../OUTPUT_FILES/AA.S0001.BXX.semd
first_line=$(head -n 1 "$seismogram")
time_shift=$(echo "$first_line" | awk '{print $1}')
time_shift=$(echo "scale=6; -1 * ($time_shift+$dt)" | bc)
echo $time_shift


vx_files_rad=()
vz_files_rad=()
for i in {1..10}; do
    printf -v idx "%04d" "$i"
    vx_files_rad+=("../OUTPUT_FILES/AA.S${idx}.BXX.semd")
    vz_files_rad+=("../OUTPUT_FILES/AA.S${idx}.BXZ.semd")
done


# vx_files_other=()
# vz_files_other=()
# for i in {10..17}; do
#     printf -v idx "%04d" "$i"
#     vx_files_other+=("../OUTPUT_FILES/AA.S${idx}.BXX.semd")
#     vz_files_other+=("../OUTPUT_FILES/AA.S${idx}.BXZ.semd")
# done





combine_files() {
  local out_file=$1
  shift
  local files=("$@")

  echo "Combining ${#files[@]} files → $out_file"

  # Create a temporary Python script for file combination
  cat > /tmp/combine_seismic.py << 'PYEOF'
import sys
import os

header_str = sys.argv[1]
time_file = sys.argv[2]  
out_file = sys.argv[3]
num_receivers = int(sys.argv[4])

# Read time column
times = []
with open(time_file, 'r') as f:
    for line in f:
        times.append(line.strip())

# Read amplitude columns
amps = [[] for _ in range(num_receivers)]
for i in range(1, num_receivers + 1):
    amp_file = f'amp_{i}.tmp'
    if os.path.exists(amp_file):
        with open(amp_file, 'r') as f:
            for line in f:
                amps[i-1].append(line.strip())

# Write output
with open(out_file, 'w') as f:
    f.write(header_str + '\n')
    for j in range(len(times)):
        line_parts = [times[j]]
        for i in range(num_receivers):
            if j < len(amps[i]):
                line_parts.append(amps[i][j])
        f.write(' '.join(line_parts) + '\n')
PYEOF

  # Extract time column from first file (with time shift)
  awk -v shift="$time_shift" 'NF >= 2 { printf "%.6e\n", $1 + shift }' "${files[0]}" > time_col.tmp

  # Build header row  
  header="#T"
  i=1
  for f in "${files[@]}"; do
    # Extract receiver number
    num=$(basename "$f" | sed 's/AA\.S0*//;s/\.BXX\.semd//;s/\.BXZ\.semd//')
    receiver_name="A${num}"
    
    # Extract amplitude column
    awk 'NF >= 2 { printf "%.6e\n", $2 }' "$f" > "amp_${i}.tmp"
    header="${header} ${receiver_name}"
    ((i++))
  done

  # Run Python script to combine files
  python3 /tmp/combine_seismic.py "$header" time_col.tmp "$out_file" ${#files[@]}

  rm -f time_col.tmp amp_*.tmp /tmp/combine_seismic.py
}


echo "Processing radial receivers (1-10)..."
combine_files "$out_vx_rad" "${vx_files_rad[@]}"
combine_files "$out_vz_rad" "${vz_files_rad[@]}"

echo ""
echo "Processing other receivers (11-18)..."
# combine_files "$out_vx_other" "${vx_files_other[@]}"
# combine_files "$out_vz_other" "${vz_files_other[@]}"
