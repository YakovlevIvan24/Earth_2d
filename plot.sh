#!/bin/bash

out1="receivers_vx.txt"
out2="receivers_vy.txt"
out3="receivers_vx_rad.txt"
out4="receivers_vy_rad.txt"
in1=./result/point_savers/A*.txt
in2=./result/point_savers/B*.txt
> "$out1"
> "$out2"
> "$out3"
> "$out4"
dt=0.002
for f in $in1; do
    # извлечь время из имени (последние 6 цифр)
    t=$(basename "$f" .txt | grep -oE '[0-9]{6}')
    # построчно объединить 9 чисел в строку
    vals=$(paste -sd' ' "$f")
    echo "$(echo "$t * $dt" | bc -l) $vals" >> "$out1"

done

for f in $in2; do
    # извлечь время из имени (последние 6 цифр)
    t=$(basename "$f" .txt | grep -oE '[0-9]{6}')
    # построчно объединить 9 чисел в строку
    vals=$(paste -sd' ' "$f")
    echo "$(echo "$t * $dt" | bc -l) $vals" >> "$out2"

done

for f in $in3; do
    # извлечь время из имени (последние 6 цифр)
    t=$(basename "$f" .txt | grep -oE '[0-9]{6}')
    # построчно объединить 9 чисел в строку
    vals=$(paste -sd' ' "$f")
    echo "$(echo "$t * $dt" | bc -l) $vals" >> "$out3"

done


for f in $in4; do
    # извлечь время из имени (последние 6 цифр)
    t=$(basename "$f" .txt | grep -oE '[0-9]{6}')
    # построчно объединить 9 чисел в строку
    vals=$(paste -sd' ' "$f")
    echo "$(echo "$t * $dt" | bc -l) $vals" >> "$out4"

done