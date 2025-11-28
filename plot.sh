#!/bin/bash

out1="receivers_vx.txt"
out2="receivers_vy.txt"
out3="receivers_vx_rad.txt"
out4="receivers_vy_rad.txt"
in1=./result/gnuplot/cyl2_2d_R_8_receivers_vx_*.txt
in2=./result/gnuplot/cyl2_2d_R_8_receivers_vy_*.txt
in3=./result/gnuplot/cyl2_2d_R_8_receivers_rad_vx_rad_*.txt
in4=./result/gnuplot/cyl2_2d_R_8_receivers_rad_vy_rad_*.txt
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