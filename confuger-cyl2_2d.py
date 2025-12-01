import numpy as np

def color_tf(condition):
    return f"\033[3{1 + int(condition)}m{condition}\033[0m"



#-------------------- Параметры --------------------
import sys
sys.path.append('../')
from params import *


# -------------------- Параметры базового расчета --------------------
c1_base = 3000
dt_base = 1e-2
steps_base = 3000
fr_save_base = 100
h_R_base = 0.1 * 1e3

CFL_base = c1_base * dt_base / h_R_base
T_base = dt_base * steps_base
dt_save_base = dt_base * fr_save_base

print(f'cfl = {CFL_base}')



# -------------------- Создание цетральной сетки --------------------
print("Квадрат")
L = 2 * R_in
lg = L  # длина
w  = L  # ширина
h_lg = h_R  # шаг по длине
h_w = h_R   # шаг по ширине

# print(lg, h_lg, lg/h_lg)
# print(w, h_w, w/h_w)
size_x = int(lg / h_lg) + 1
size_y = int(w / h_w) + 1
# делаем число нечетным
size_x += (size_x + 1) % 2
size_y += (size_y + 1) % 2
# h_lg = (lg + h_lg) / size_x
# h_w = (w + h_w) / size_y
h_lg = lg / (size_x - 1)
h_w = w / (size_y - 1)
origin_x = x0 - lg / 2
origin_y = y0 - w / 2

# добавляю по две точки с каждой стороны
size_x += 4
size_y += 4
origin_x -= 2 * h_lg
origin_y -= 2 * h_w

print()
print(f"size = {size_x}, {size_y}")
print(f"origin = {origin_x}, {origin_y}")
print(f"spacing = {h_lg}, {h_w}")
print()

print("Координаты импульса")
print()
print(f"index = {int((size_x - 1) / 2)}, {int((size_y - 1) / 2)}, 0")
print()

print("--------------------Проверки--------------------")
x_end = origin_x + h_lg * (size_x - 1)
print(f"{color_tf(abs(x_end) - abs(origin_x) == 0)}    Симметричность квадрата; x_end = {x_end}; |x_end| - |x_0| = {abs(x_end) - abs(origin_x)}")
print(f"{color_tf(size_x % 2 == 1 and size_y % 2 == 1)}    Количество точек по направлениям нечетное, чтобы точно в центре задать импульс")


# параметры волнистой границы
A = 1.0 * 1e3  # амплитуда волны
k = 5     # количество волн вдоль окружности

# -------------------- Создание сетки кольца --------------------
def kuns(x, y):
    P0 = Q0(0)
    P1 = Q0(1)
    P2 = Q1(0)
    P3 = Q1(1)
    return (1 - x) * Q0(y) + x * Q1(y) + (1 - y) * Q2(x) + y * Q3(x) \
           - (1 - x) * (1 - y) * P0 - x * (1 - y) * P2 - (1 - x) * y * P1 - x * y * P3

# -------------------- Границы --------------------
# нижняя окружность (внутренняя)
def Q2(t):
    theta = 2 * np.pi * t
    return R_in * np.array([np.cos(theta), np.sin(theta)])

# верхняя окружность (внешняя волнистая)
def Q3(t):
    theta = 2 * np.pi * t
    r_outer = R
    return r_outer * np.array([np.cos(theta), np.sin(theta)])

# def Q3(t):
#     theta = 2 * np.pi * t
#     r_outer = R + A * np.sin(k * theta)
#     return r_outer * np.array([np.cos(theta), np.sin(theta)])



# боковые границы — радиальные линии (θ=0 и θ=2π)
def Q0(t):
    theta = 0
    r = R_in + t * ((R + A * np.sin(k * theta)) - R_in)
    return r * np.array([np.cos(theta), np.sin(theta)])




def Q1(t):
    theta = 2 * np.pi
    r = R_in + t * ((R + A * np.sin(k * theta)) - R_in)
    return r * np.array([np.cos(theta), np.sin(theta)])

# -------------------- Сетка --------------------
ksi_arr = []
eta_arr = []
dzeta_arr = []

R_middle = (R + R_in) / 2
x_n = int(2 * np.pi * R_middle / h_R) + 1  # шаг по окружности
y_n = int((R - R_in) / h_R) + 1            # шаг по радиусу
z_n = 1

# N_recievers = 9
# t = np.linspace(0,1,N_recievers)
# theta = np.linspace(0, 2 * np.pi, N_recievers, endpoint=False)
# x_res, y_res = Q3(t)
# i = 0
for y in np.linspace(0, 1, y_n):           # вдоль радиуса
    for x in np.linspace(1, 0, x_n):       # вдоль окружности
        P = kuns(x, y)
        # if P[0] == x_res[i] and P[1] == y_res[i]:
            # i +=1
        ksi_arr.append(P[0])
        eta_arr.append(P[1])
        dzeta_arr.append(0.0)

# print(f"x = {ksi_arr}")
# print(f"y = {eta_arr}")
# print(f"z = {dzeta_arr}")

print(f"size = {x_n}, {y_n}, {z_n}")
np.array(ksi_arr).astype('f').tofile('grids/x_external.bin')
np.array(eta_arr).astype('f').tofile('grids/y_external.bin')
np.array(dzeta_arr).astype('f').tofile('grids/z_external.bin')

coords = np.column_stack((np.array(ksi_arr), np.array(eta_arr)))  # shape (x_n*y_n, 2)

# --- целевые точки (приёмники) на внешней границе ---
N_receivers = 9
thetas = np.linspace(0, 2*np.pi, N_receivers, endpoint=False)
# параметры сетки
i_y = y_n - 1  # внешний радиус
i_x_list = []

for theta in thetas:
    # нормированный параметр вдоль окружности: t = θ / (2π)
    t = theta / (2*np.pi)

    # поскольку x идёт от 1 -> 0, переворачиваем параметр:
    x_param = 1 - t

    # индекс вдоль окружности
    i_x = int(round(x_param * (x_n - 1)))
    i_x_list.append(i_x)

indices_xy = [f'{i_x+1}, {i_y+1}' for i_x in i_x_list]


rect_saver_points = ', '.join(indices_xy)

# --- целевые точки (приёмники) на внешней границе ---
N_receivers = 9
# t = np.linspace(0,1,N_recievers)
# theta = np.linspace(0, 2 * np.pi, N_recievers, endpoint=False)
i_x = 0              # при x = 1 → θ = 0
i_y_list = np.linspace(0, y_n - 1, 10, dtype=int)
indices_xy_rad = [f'{i_x+1}, {i_y+1}' for i_y in i_y_list]


# indices_xy_rad = [f'{0}, {i_y}' for i_y in i_ylist]



rect_saver_points_rad = ', '.join(indices_xy_rad)



# -------------------- Вычисление прочих параметров --------------------
CFL = CFL_base
c1 = c1_base

dt = CFL * h_R / c1
steps = 3000
# steps = int(T_base / dt)
fr_save = int(dt_save_base / dt)
compression = 1e10

print(f"Шаг и количество шагов для расчета с CFL = {CFL} и временем расчета T = {T_base}")
print(f"dt = {dt}")
print(f"steps = {steps}")
print()
print(f"Частота сохранения, чтобы сохранять каждые {dt_save_base} секунд")
print(f"save = {fr_save}")
















# -------------------- Создание сетки recievers --------------------
closest_x = []
closest_y = []

closest_x_rad = []
closest_y_rad = []


N_recievers = 9
t = np.linspace(0,1,N_recievers)
theta = np.linspace(0, 2 * np.pi, N_recievers, endpoint=False)
x_res, y_res = Q3(t)
print('x_res shape = ', np.array(x_res).shape)



for xr, yr in zip(x_res, y_res):
    # Compute squared distances from all ksi/eta points to this receiver
    dist2 = (ksi_arr - xr)**2 + (eta_arr - yr)**2
    idx = np.argmin(dist2)  # index of the closest point

    closest_x.append(ksi_arr[idx])
    closest_y.append(eta_arr[idx])



print('closest_x shape = ', np.array(closest_x).shape)

z_res = np.full_like(closest_x, 0)

# x_res = R_recievers * np.cos(theta)
# y_res = R_recievers * np.sin(theta)
# z_res = [0] * N_recievers

np.array(closest_x).astype('f').tofile(f"./grids/x_R_{str(R_recievers).replace('.', '_')}_receivers.bin")
np.array(closest_y).astype('f').tofile(f"./grids/y_R_{str(R_recievers).replace('.', '_')}_receivers.bin")
np.array(z_res).astype('f').tofile(f"./grids/z_R_{str(R_recievers).replace('.', '_')}_receivers.bin")


N_receivers_rad = 10
radial = Q3(0)
x_res_1 = np.linspace(R_in, radial[0], N_receivers_rad)
y_res_1 = np.full_like(x_res_1, radial[1])



for xr, yr in zip(x_res_1, y_res_1):
    # Compute squared distances from all ksi/eta points to this receiver
    dist2 = (ksi_arr - xr)**2 + (eta_arr - yr)**2
    idx = np.argmin(dist2)  # index of the closest point
    closest_x_rad.append(ksi_arr[idx])
    closest_y_rad.append(eta_arr[idx])

with open('receivers_coords.txt', 'w') as f:
    for x_c, y_c in zip(closest_x_rad, closest_y_rad):
        f.write(f"{x_c} {y_c}\n")

# closest_x_rad.append(closest_x[1])
# closest_y_rad.append(closest_y[1])



z_res_1 = np.full_like(closest_x_rad, 0)

np.array(closest_x_rad).astype('f').tofile(f"./grids/x_R_{str(R_recievers).replace('.', '_')}_receivers_rad.bin")
np.array(closest_y_rad).astype('f').tofile(f"./grids/y_R_{str(R_recievers).replace('.', '_')}_receivers_rad.bin")
np.array(z_res_1).astype('f').tofile(f"./grids/z_R_{str(R_recievers).replace('.', '_')}_receivers_rad.bin")

size_recievers = (1,N_receivers, 1)

# Почему x-y перепутаны? в цикле y -> по радиусу, x - по углу. 
size_recievers_rad = (1,N_receivers_rad,1)


sp1x, sp1y = 25000, 0

# -------------------- Генерация конфигурационного файла --------------------
template = ""
with open("cyl2_2d-template.conf") as f:
    template = f.read()

new_conf = template.format(
    dt                         = f"dt = {dt}",
    steps                      = f"steps = {steps}",
    cyl2_2d_center_size        = f"size = {size_x}, {size_y}",
    cyl2_2d_center_origin      = f"origin = {origin_x}, {origin_y}",
    cyl2_2d_center_spacing     = f"spacing = {h_lg}, {h_w}",
    cyl2_2d_center_compression = f"compression = {compression}",
    cyl2_2d_center_gauss_w     = f"gauss_w = {gauss_w}",
    cyl2_2d_center_index       = f"index = {int((size_x - 1) / 2)}, {int((size_y - 1) / 2)}, 0",
    cyl2_2d_external_size      = f"size = {x_n}, {y_n}, {z_n}",
    cyl2_2d_R_8_receivers_size = f"size = {size_recievers[0]}, {size_recievers[1]}, {size_recievers[2]}",
    save                       = f"save = {fr_save}",
    cyl2_2d_R_8_receivers_rad_size  = f"size = {size_recievers_rad[0]}, {size_recievers_rad[1]}, {size_recievers_rad[2]}",
    coords                     = f'coords = {sp1x}, {sp1y}'
)

with open("cyl2_2d.conf", 'w') as f:
    f.write(new_conf)



# -------------------- Для постинтерполяции --------------------
filename_input_post_interpolation = "input-post_interpolation.txt"
file_input_post_interpolation  = "filename ghost direction size_x size_y size_z\n"  # генерация входного файла для постынтерполяции
file_input_post_interpolation += f"forward_cyl2_2d_center_cyl2_2d_external.txt 1 Y0 {x_n} {y_n} {z_n}\n"
file_input_post_interpolation += f"backward_cyl2_2d_center_cyl2_2d_external.txt 0 external_to_center {size_x} {size_y} 1\n"

with open(filename_input_post_interpolation, "w") as f:
    f.write(file_input_post_interpolation)

