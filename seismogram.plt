# === Общие настройки ===
set terminal pngcairo size 1800,1000 enhanced font 'Arial,12'
set grid
set xlabel 'Time (s)'
set ylabel 'Receiver #'
unset key
set xrange [0:20]

# === Параметры ===
scale = 1e-2       # растяжение сигнала
scale1 = 0.8e13
offset = 1.0      # отступ между трассами
shift_diff = -0.7 # сдвиг для графика разницы
linewidth = 2
N = 10            # число ресиверов

# Добавляем смещение синих линий
offset_blue = 2.0

set title "Vx на границе. Синий - rect, красный - specfem2d"


# ==========================================================
# === VX обычные ресиверы ===
# ==========================================================
set output 'compare_all_vx.png'
plot \
  for [i=2:(N+1)] 'receivers_vx_derivative.txt' \
      using 1:(column(i)*scale + (N-i+1)*offset ) \
      with lines lw linewidth lc rgb '#0000CC' title 'solver_vx', \
  for [i=2:(N+1)] './specfem_project/DATA/specfem_vx.txt' \
      using 1:(column(i)*scale1 + (N-i+1)*offset) \
      with lines lw linewidth lc rgb '#CC0000' title 'specfem_vx'

set title "Vy на границе. Синий - rect, красный - specfem2d"
# ==========================================================
# === VY обычные ресиверы ===
# ==========================================================
set output 'compare_all_vy.png'


plot \
  for [i=2:(N+1)] 'receivers_vy_derivative.txt' \
      using 1:(column(i)*scale + (N-i+1)*offset) \
      with lines lw linewidth lc rgb '#0000CC' title 'solver_vy', \
  for [i=2:(N+1)] './specfem_project/DATA/specfem_vz.txt' \
      using 1:(column(i)*scale1 + (i)*offset) \
      with lines lw linewidth lc rgb '#CC0000' title 'specfem_vz'


# ==========================================================
# === VX радиальные ресиверы ===
# ==========================================================

set title "Vx на по радиусу. Синий - rect, красный - specfem2d"

set output 'compare_all_vx_rad.png'
plot \
  for [i=2:(N+1)] 'receivers_vx_rad_derivative.txt' \
      using 1:(column(i)*scale + (N-i+1)*offset + 2) \
      with lines lw linewidth lc rgb '#0000CC' title 'solver_vx_rad', \
  for [i=2:(N+1)] './specfem_project/DATA/specfem_vx_rad.txt' \
      using 1:(column(i)*scale1 + (i)*offset) \
      with lines lw linewidth lc rgb '#CC0000' title 'specfem_vx_rad'


# ==========================================================
# === VY радиальные ресиверы ===
# ==========================================================


set title "Vy на по радиусу. Синий - rect, красный - specfem2d"
set output 'compare_all_vy_rad.png'
plot \
  for [i=2:(N+1)] 'receivers_vy_rad_derivative.txt' \
      using 1:(column(i)*scale + (N-i+1)*offset + offset_blue) \
      with lines lw linewidth lc rgb '#0000CC' title 'solver_vy_rad', \
  for [i=2:(N+1)] './specfem_project/DATA/specfem_vz_rad.txt' \
      using 1:(column(i)*scale1 + (i)*offset) \
      with lines lw linewidth lc rgb '#CC0000' title 'specfem_vz_rad'

unset output


# ==========================================================
# === Интерактивный просмотр VX радиальных ===
# ==========================================================

set output 'compare_all_vx_rad.png'
plot \
  for [i=2:(N+1)] 'receivers_vx_rad_derivative.txt' \
      using 1:(column(i)*scale + (N-i+1)*offset + offset_blue - 1) \
      with lines lw linewidth lc rgb '#0000CC', \
  for [i=2:(N+1)] './specfem_project/DATA/specfem_vx_rad.txt' \
      using 1:(column(i)*scale1 + (i)*offset) \
      with lines lw linewidth lc rgb '#CC0000'

unset output


# pause -1
