#!/bin/bash
# Объединяет данные SPECFEM2D по ресиверам
# Радиальные ресиверы (AA.S0001-AA.S0010) -> specfem_vx_rad.txt, specfem_vz_rad.txt
# Остальные ресиверы (AA.S0011-AA.S0018) -> specfem_vx.txt, specfem_vz.txt

out_vx_rad="specfem_A_vx.txt"
out_vz_rad="specfem_A_vz.txt"
out_vx_other="specfem_B_vx.txt"
out_vz_other="specfem_B_vz.txt"

dt=-0.00

# Название ресивера может поменяться из-за изменения dt
seismogram=../OUTPUT_FILES/AA.S0001.BXX.semd
first_line=$(head -n 1 "$seismogram")
time_shift=$(echo "$first_line" | awk '{print $1}')
time_shift=$(echo "scale=6; -1 * ($time_shift+$dt)" | bc)
echo $time_shift

vx_files_rad+=("../OUTPUT_FILES/AA.S0001.BXX.semd")
vz_files_rad+=("../OUTPUT_FILES/AA.S0001.BXZ.semd")

vx_files_other=()
vz_files_other=()

vx_files_other+=("../OUTPUT_FILES/AA.S0002.BXX.semd")
vz_files_other+=("../OUTPUT_FILES/AA.S0002.BXZ.semd")




combine_files() {
  local out_file=$1
  shift
  local files=("$@")


  echo "Combining ${#files[@]} files → $out_file"

  awk -v shift="$time_shift" '
    NF >= 2 { printf "%.6f\n", $1 + shift }
  ' "${files[0]}" > time_col.tmp

  i=1
  for f in "${files[@]}"; do
    awk 'NF >= 2 { print $2 }' "$f" > "amp_${i}.tmp"
    ((i++))
  done


  paste time_col.tmp amp_*.tmp > "$out_file"

  rm -f time_col.tmp amp_*.tmp
}


echo "Processing radial receivers (1-10)..."
combine_files "$out_vx_rad" "${vx_files_rad[@]}"
combine_files "$out_vz_rad" "${vz_files_rad[@]}"

echo ""
echo "Processing other receivers (11-18)..."
combine_files "$out_vx_other" "${vx_files_other[@]}"
combine_files "$out_vz_other" "${vz_files_other[@]}"
