#!/bin/bash
h=$1
out1="../data/$h/rect/A_vx.txt"
# out2="../data/$h/rect/A_vy.txt"
# out3="../data/$h/rect/B_vx.txt"
# out4="../data/$h/rect/B_vy.txt"
in1="../data/$h/rect/gnuplot/A_vx*.txt"
# in2="../data/$h/rect/gnuplot/A_vy*.txt"
# in3="../data/$h/rect/gnuplot/B_vx*.txt"
# in4="../data/$h/rect/gnuplot/B_vy*.txt"
> "$out1"
# > "$out2"
# > "$out3"
# > "$out4"
dt=$(jq '.t_rect' ../params.json)
echo $dt
for f in $in1; do
    # извлечь время из имени (последние 6 цифр)
    t=$(basename "$f" .txt | grep -oE '[0-9]{6}')
    # построчно объединить 9 чисел в строку
    vals=$(paste -sd' ' "$f")
    echo "$(echo "$t * $dt" | bc -l) $vals" >> "$out1"

done

# for f in $in2; do
#     # извлечь время из имени (последние 6 цифр)
#     t=$(basename "$f" .txt | grep -oE '[0-9]{6}')
#     # построчно объединить 9 чисел в строку
#     vals=$(paste -sd' ' "$f")
#     echo "$(echo "$t * $dt" | bc -l) $vals" >> "$out2"

# done

# for f in $in3; do
#     # извлечь время из имени (последние 6 цифр)
#     t=$(basename "$f" .txt | grep -oE '[0-9]{6}')
#     # построчно объединить 9 чисел в строку
#     vals=$(paste -sd' ' "$f")
#     echo "$(echo "$t * $dt" | bc -l) $vals" >> "$out3"

# done


# for f in $in4; do
#     # извлечь время из имени (последние 6 цифр)
#     t=$(basename "$f" .txt | grep -oE '[0-9]{6}')
#     # построчно объединить 9 чисел в строку
#     vals=$(paste -sd' ' "$f")
#     echo "$(echo "$t * $dt" | bc -l) $vals" >> "$out4"

# done

