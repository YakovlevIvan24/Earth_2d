import numpy as np
import json
from read_mars import interpolate
def color_tf(condition):
    return f"\033[3{1 + int(condition)}m{condition}\033[0m"



# -------------------- Параметры базового расчета --------------------
with open('../params.json', 'r', encoding='utf-8') as f:
    params = json.load(f)

R = params['R']
R_in = params['R_in']
h_R = params['h_R']
x0 = params['x0']
y0 = params['y0']
R_recievers = params['R_receivers']
gauss_w = params['gauss_w']

c1_base = params['c_p']
dt_base = params['t_rect']
steps_base = params['n_steps_rect']
fr_save_base = 100
T = params['T']

CFL = params['cfl']
c1 = c1_base

dt = dt_base
steps = params['n_steps_rect']
fr_save = 100
compression = 1

print(f"Шаг и количество шагов для расчета с CFL = {CFL} и временем расчета T = {T}")
print(f"dt = {dt}")
print(f"steps = {steps}")
print(f"save = {fr_save}")


print(f'cfl = {CFL}')



# -------------------- Создание цетральной сетки --------------------
print("Квадрат")
L = 2 * R_in
lg = L  # длина
w  = L  # ширина
h_lg = int(h_R)  # шаг по длине
h_w = int(h_R)   # шаг по ширине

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


file_data = 'megr90n000eb.img'

data_shape = (2880,5760)
offset = 3396000

sector_deg = 0.25
sector_rad = sector_deg / 180 * np.pi

# центр сектора — например, theta = 0
theta_center = 0


data = np.fromfile(file_data, dtype='>i2').reshape(data_shape).astype(float)
data += offset
# print(data)
dtheta = 1/16 / 180 * np.pi
olymp_deg = 226.2 / 180 * np.pi
olymp_idx = int(olymp_deg / dtheta)
olymp_idx_second = int(int(olymp_idx + 5760 / 2) % 5760)
print(olymp_idx)
r = np.concatenate([data[:,olymp_idx], data[::-1,olymp_idx_second]])


Theta = np.linspace(0, 2*np.pi, len(r))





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
# def Q3(t):
#     if np.isscalar(t):
#         idx = np.argmin(np.abs(2*np.pi*t - Theta))
#         prev_idx = idx - 1 if idx != 0 else 0
#     else:
#         idx = np.array([np.argmin(np.abs(2*np.pi*v - Theta)) for v in t])
#         prev_idx = [i - 1 if i != 0 else 0 for i in idx]
#     # idx = ((t * len(r)) % len(r)).astype(int)
#     theta1 = 2*np.pi * t 
#     # idx = np.array([np.argmin(v - Theta) for v in t])
    
#     # r_outer = (r[idx] + r[prev_idx]) / 2
#     r_outer = r[idx]
#     # dtheta = Theta[idx]
#     # print(t)
#     # print(idx)
#     ans = r_outer * np.array([np.cos(theta1), np.sin(theta1)])
#     # print(np.linalg.norm(ans))
#     return ans

def Q3(t):
    theta = 2 * np.pi * t
    return R * np.array([np.cos(theta), np.sin(theta)])



print(np.max(r))
print(np.min(r))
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

x_center = []
y_center = []
z_center = []

for i in range(size_y):
    for j in range(size_x):
        x,y = origin_x + j * h_R, origin_y + i * h_R
        x_center.append(x)
        y_center.append(y)
        z_center.append(0)

np.array(x_center).flatten().astype('f').tofile('grids/x_center.bin')
np.array(y_center).flatten().astype('f').tofile('grids/y_center.bin')
np.array(z_center).flatten().astype('f').tofile('grids/z_center.bin')


ksi_arr = []
eta_arr = []
dzeta_arr = []

R_middle = (R + R_in) / 2
x_n = 4*size_x + 1  # шаг по окружности
y_n = int((R - R_in) / h_R) + 1            # шаг по радиусу
z_n = 1


N_A_receivers = 8
A_thetas = np.linspace(0, 2*np.pi, N_A_receivers, endpoint=False)
A_receivers = R * np.column_stack((np.cos(A_thetas), np.array(np.sin(A_thetas))))
eps = 1e2
saver_A_points = []

N_B_receivers = 9
B_r = np.linspace(R_in, R, N_B_receivers, endpoint=False)
B_receivers = np.column_stack((B_r * np.cos(0), B_r*np.array(np.sin(0))))
eps_b = 1e2
saver_B_points = []


for y in np.linspace(0, 1, y_n):           # вдоль радиуса
    for x in np.linspace(1, 0, x_n):       # вдоль окружности
        P = kuns(x, y)
        dist_A = np.linalg.norm(A_receivers - P, axis=1) # <- PROBLEM
        if np.any(dist_A < eps):
            saver_A_points.append(P) 

        dist_B = np.linalg.norm(B_receivers - P, axis=1)
        if np.any(dist_B < eps_b):
            saver_B_points.append(P) 

        ksi_arr.append(P[0])
        eta_arr.append(P[1])
        dzeta_arr.append(0.0)


print(f"size = {x_n}, {y_n}, {z_n}")
np.array(ksi_arr).astype('f').tofile('grids/x_external.bin')
np.array(eta_arr).astype('f').tofile('grids/y_external.bin')
np.array(dzeta_arr).astype('f').tofile('grids/z_external.bin')

# coords = np.column_stack((np.array(ksi_arr), np.array(eta_arr)))  # shape (x_n*y_n, 2)

np.savetxt('A_receiver_coords.txt', np.array(saver_A_points), fmt='%.4e', delimiter=' ', header='x y', comments='')
np.savetxt('B_receiver_coords.txt', np.array(saver_B_points), fmt='%.4e', delimiter=' ', header='x y', comments='')
#todo - как сохраняются данные если в eps несколько точек
#toto - в файле с координатами ресиверы против часовой, а в specfem - по часовой - N-i-1
#todo - пока что сетки сильно разные
# новый filler
# скормить продиффиренцированный файл
# привести scal-ы
#todo на полупространствах в отражением.
# Диффенреницирование не должно давать scale из-за dt
# посмотреть физическую постановку в specfem
# сдвиг dt, dt/2

# -------------------- Вычисление прочих параметров --------------------
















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

np.array(closest_x).astype('f').tofile(f"./grids/x_receivers_B.bin")
np.array(closest_y).astype('f').tofile(f"./grids/y_receivers_B.bin")
np.array(z_res).astype('f').tofile(f"./grids/z_receivers_B.bin")


N_receivers_rad = 10
radial = Q3(np.array([0]))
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

np.array(closest_x_rad).astype('f').tofile(f"./grids/x_receivers_A.bin")
np.array(closest_y_rad).astype('f').tofile(f"./grids/y_receivers_A.bin")
np.array(z_res_1).astype('f').tofile(f"./grids/z_receivers_A.bin")

size_recievers = (1,N_A_receivers, 1)

# Почему x-y перепутаны? в цикле y -> по радиусу, x - по углу. 
size_recievers_rad = (1,N_receivers_rad,1)


sp1x, sp1y = 25000, 0

# -------------------- Генерация конфигурационного файла --------------------


# with open('../params.json') as f:
#     params = json.load(f)

# params['n_r'] = y_n
# params['n_theta'] = x_n

files_external = ['grids/x_external.bin', 'grids/y_external.bin', 'grids/z_external.bin']

size_external = (y_n, x_n)
# rho = interpolate(files_external, 'density',size_external, 'external')
# cz = interpolate(files_external, 'Vp', size_external, 'external')
# cb = interpolate(files_external, 'Vs', size_external, 'external')


size_center = (size_y, size_x)
files_center = ['grids/x_center.bin', 'grids/y_center.bin', 'grids/z_center.bin']
# interpolate(files_center, 'density',size_center, 'center')
# interpolate(files_center, 'Vp', size_center, 'center')
# interpolate(files_center, 'Vs', size_center, 'center')

rho = interpolate(files_external, 'rho',size_external, 'external')
cz = interpolate(files_external, 'c1', size_external, 'external')
cb = interpolate(files_external, 'c2', size_external, 'external')

rho = interpolate(files_center, 'rho',size_center, 'center')
cz = interpolate(files_center, 'c1', size_center, 'center')
cb = interpolate(files_center, 'c2', size_center, 'center')




template = ""
with open("earth_template.conf") as f:
    template = f.read()

new_conf = template.format(
    dt                         = f"dt = {dt}",
    steps                      = f"steps = {steps}",
    center_size        = f"size = {size_x}, {size_y}, 1",
    center_origin      = f"origin = {origin_x}, {origin_y}",
    center_spacing     = f"{h_R}",
    center_compression = f"compression = {compression}",
    center_gauss_w     = f"gauss_w = {gauss_w}",
    center_index       = f"index = {int((size_x - 1) / 2)}, {int((size_y - 1) / 2)}, 0",
    external_size      = f"size = {x_n}, {y_n}, {z_n}",
    receivers_B_size= f"size = {size_recievers[0]}, {size_recievers[1]}, {size_recievers[2]}",
    save                       = f"save = {fr_save}",
    receivers_A_size  = f"size = {size_recievers_rad[0]}, {size_recievers_rad[1]}, {size_recievers_rad[2]}",
    coords                     = f'coord = {sp1x}, {sp1y}'
)

with open("earth.conf", 'w') as f:
    f.write(new_conf)



# -------------------- Для постинтерполяции --------------------
filename_input_post_interpolation = "input-post_interpolation.txt"
file_input_post_interpolation  = "filename ghost direction size_x size_y size_z\n"  # генерация входного файла для постынтерполяции
file_input_post_interpolation += f"forward_center_external.txt 1 Y0 {x_n} {y_n} {z_n}\n"
file_input_post_interpolation += f"backward_center_external.txt 0 external_to_center {size_x} {size_y} 1\n"

with open(filename_input_post_interpolation, "w") as f:
    f.write(file_input_post_interpolation)

