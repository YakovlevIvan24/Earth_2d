# === Общие настройки ===
set terminal pngcairo size 1800,1000 enhanced font 'Arial,12'
set grid
set xlabel 'Time (s)'
set ylabel 'Receiver #'
unset key
set xrange [0:20]

# === Параметры ===
scale = 1e10       # растяжение сигнала
offset = 1.0      # отступ между трассами
shift_diff = -0.7 # сдвиг для графика разницы
linewidth = 2
N = 10            # число ресиверов

# ==========================================================
# === VX обычные ресиверы ===
# ==========================================================
set output 'compare_all_vx.png'
plot \
  for [i=2:(N+1)] 'specfem_vx.txt' \
      using 1:(column(i)*scale + (N-i+1)*offset) \
      with lines lw linewidth lc rgb '#0000CC' title 'solver_vx', \


# ==========================================================
# === Vz обычные ресиверы ===
# ==========================================================
set output 'compare_all_vz.png'
plot \
  for [i=2:(N+1)] 'specfem_vz.txt' \
      using 1:(column(i)*scale + (N-i+1)*offset) \
      with lines lw linewidth lc rgb '#0000CC' title 'solver_vz', \

# ==========================================================
# === VX радиальные ресиверы ===
# ==========================================================
set output 'compare_all_vx_rad.png'
plot \
  for [i=2:(N+1)] 'specfem_vx_rad.txt' \
      using 1:(column(i)*scale + (N-i+1)*offset) \
      with lines lw linewidth lc rgb '#0000CC' title 'solver_vx_rad', \


# ==========================================================
# === Vz радиальные ресиверы ===
# ==========================================================
set output 'compare_all_vz_rad.png'
plot \
  for [i=2:(N+1)] 'specfem_vz_rad.txt' \
      using 1:(column(i)*scale + (N-i+1)*offset) \
      with lines lw linewidth lc rgb '#0000CC' title 'solver_vz_rad', \


unset output


# ==========================================================
# === Интерактивный просмотр VX радиальных ===
# ==========================================================
set terminal qt size 1200,800 title "SPECFEM vs Solver (VX radial)"
plot \
  for [i=2:(N+1)] 'specfem_vx_rad.txt' \
      using 1:(column(i)*scale + (N-i+1)*offset) \
      with lines lw linewidth lc rgb '#0000CC', \

pause -1