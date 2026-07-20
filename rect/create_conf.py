import numpy as np
import json
from mars_interpolation import interpolate
def color_tf(condition):
    return f"\033[3{1 + int(condition)}m{condition}\033[0m"



# -------------------- Параметры базового расчета --------------------
with open('../params.json', 'r', encoding='utf-8') as f:
    params = json.load(f)


offset = 3396000
depth_outer_core = 1681.144 *1e3
R_outer_core = offset - depth_outer_core



R = params['R']
# R = R_outer_core
print(R)
R_in = params['R_in']
# R_in = R_outer_core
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
L = 2*R_in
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




# -------------- Учет топографии ----------------
file_data = 'megr90n000eb.img'

data_shape = (2880,5760)


sector_deg = 0.25
sector_rad = sector_deg / 180 * np.pi


data = np.fromfile(file_data, dtype='>i2').reshape(data_shape).astype(float)
data += offset

dtheta = 360 / 5760 / 180 * np.pi
olymp_deg = 226.2 / 180 * np.pi
olymp_idx1 = int(olymp_deg / dtheta) # от 0 до 180
olymp_idx2 = int(int(olymp_idx1 + 5760 / 2) % 5760) # от 180 до 360

r = np.concatenate([data[:,olymp_idx1], data[::-1,olymp_idx2]])
R = r.mean() - 5000
# R = R_outer_core
pos_x, pos_y = 0, r.mean() - 30000 # 30000 - подгоночная величина чтобы уменьшить кинематическую ошибку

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

# верхняя окружность, здесь учитывается топография
def Q3(t):
    if np.isscalar(t):
        idx = np.argmin(np.abs(2*np.pi*t - Theta))
    else:
        idx = np.array([np.argmin(np.abs(2*np.pi*v - Theta)) for v in t])


    theta_param = 2*np.pi * t 
    r_outer = r[idx]
    ans = r_outer * np.array([np.cos(theta_param), np.sin(theta_param)])

    return ans


# использовать эту функцию если нужно без топографии
# def Q3(t):
#     theta = 2 * np.pi * t
#     return R * np.array([np.cos(theta), np.sin(theta)])


# боковые границы — радиальные линии (θ=0 и θ=2π)
def Q0(t):
    theta = 0
    r = R_in + t * (R - R_in)
    return r * np.array([np.cos(theta), np.sin(theta)])




def Q1(t):
    theta = 2 * np.pi
    r = R_in + t * (R  - R_in)
    return r * np.array([np.cos(theta), np.sin(theta)])

# -------------------- Центральная сетка --------------------

x_center = []
y_center = []
z_center = []


# Не RectGridFactory потому что, если я правильно помню иначе не задать переменные параметры среды
for i in range(size_y):
    for j in range(size_x):
        x,y = origin_x + j * h_R, origin_y + i * h_R
        x_center.append(x)
        y_center.append(y)
        z_center.append(0)

np.array(x_center).flatten().astype('f').tofile('grids/x_center.bin')
np.array(y_center).flatten().astype('f').tofile('grids/y_center.bin')
np.array(z_center).flatten().astype('f').tofile('grids/z_center.bin')



# -------------------- Внешняя сетка --------------------

ksi_arr = []
eta_arr = []
dzeta_arr = []

ksi_arr1 = []
eta_arr1 = []
dzeta_arr1 = []
y_n1, x_n1 = -float('inf'),-float('inf')
z_n1 = 0

R_middle = (R + R_in) / 2
x_n = 4*size_x + 1  # шаг по окружности
y_n = int((R - R_in) / h_R * R/R_outer_core) + 1            # шаг по радиусу
z_n = 1
print(y_n, x_n)
x_n2 = -float('inf')
y_n2 = -float('inf')
z_n2 = 0
boundary = False
for q, y in enumerate(np.linspace(0, 1, y_n)):           # вдоль радиуса
    for p, x in enumerate(np.linspace(1, 0, x_n)):       # вдоль окружности
        P = kuns(x, y)

        r12 = np.sqrt(P[0]**2 + P[1]**2)
        if r12 <= R_outer_core:
            y_n1 = q
            ksi_arr1.append(P[0])
            eta_arr1.append(P[1])
            dzeta_arr1.append(0.0)

        else:
            if boundary == False:
                ksi_arr.extend(ksi_arr1[-x_n:])
                eta_arr.extend(eta_arr1[-x_n:])
                dzeta_arr.extend([0.0] * x_n)
                boundary = True

            ksi_arr.append(P[0])
            eta_arr.append(P[1])
            dzeta_arr.append(0.0)
        

x_n1 = x_n
y_n1 +=1
z_n1 = 1

x_n2 = x_n 
y_n2 = y_n - y_n1 + 1
z_n2 = 1
print(f"size = {x_n2}, {y_n2}, {z_n2}")
print(f"size1 = {x_n1}, {y_n1}, {z_n}")
print(max(ksi_arr))
np.array(ksi_arr).astype('f').tofile('grids/x_external.bin')
np.array(eta_arr).astype('f').tofile('grids/y_external.bin')
np.array(dzeta_arr).astype('f').tofile('grids/z_external.bin')


np.array(ksi_arr1).astype('f').tofile('grids/x_outer_core.bin')
np.array(eta_arr1).astype('f').tofile('grids/y_outer_core.bin')
np.array(dzeta_arr1).astype('f').tofile('grids/z_outer_core.bin')



# -------------------- Создание сеток recievers --------------------
closest_x = []
closest_y = []

closest_x_rad = []
closest_y_rad = []


N_recievers = 9
t = np.linspace(0,1,N_recievers)
theta = np.linspace(0, 2 * np.pi, N_recievers, endpoint=False)
x_rec, y_rec = Q3(t)



for xr, yr in zip(x_rec, y_rec):
    
    dist2 = (ksi_arr - xr)**2 + (eta_arr - yr)**2
    idx = np.argmin(dist2)

    closest_x.append(ksi_arr[idx])
    closest_y.append(eta_arr[idx])


z_res = np.full_like(closest_x, 0)


np.array(closest_x).astype('f').tofile(f"./grids/x_receivers_B.bin")
np.array(closest_y).astype('f').tofile(f"./grids/y_receivers_B.bin")
np.array(z_res).astype('f').tofile(f"./grids/z_receivers_B.bin")


N_receivers_rad = 10
radial = Q3(np.array([0]))
x_rec_rad = np.linspace(R_in, radial[0], N_receivers_rad)
y_rec_rad = np.full_like(x_rec_rad, radial[1])


# Ищу ближаюшую точку на сетке и ставлю в нее ресивер
for xr, yr in zip(x_rec_rad, y_rec_rad):
    
    dist2 = (ksi_arr - xr)**2 + (eta_arr - yr)**2
    idx = np.argmin(dist2)
    closest_x_rad.append(ksi_arr[idx])
    closest_y_rad.append(eta_arr[idx])



z_res_1 = np.full_like(closest_x_rad, 0)

np.array(closest_x_rad).astype('f').tofile(f"./grids/x_receivers_A.bin")
np.array(closest_y_rad).astype('f').tofile(f"./grids/y_receivers_A.bin")
np.array(z_res_1).astype('f').tofile(f"./grids/z_receivers_A.bin")

size_recievers = (1,N_recievers, 1)
size_recievers_rad = (1,N_receivers_rad,1)



# -------------------- Создание файлов с параметрами среды --------------------


files_external = ['grids/x_external.bin', 'grids/y_external.bin', 'grids/z_external.bin']

size_external = (y_n2, x_n2)


size_center = (size_y, size_x)
files_center = ['grids/x_center.bin', 'grids/y_center.bin', 'grids/z_center.bin']

size_outer_core = (y_n1, x_n1)
files_outer_core = ['grids/x_outer_core.bin', 'grids/y_outer_core.bin', 'grids/z_outer_core.bin']

rho = interpolate(files_external, 'rho',size_external, 'external')
cz = interpolate(files_external, 'c1', size_external, 'external')
cb = interpolate(files_external, 'c2', size_external, 'external')

rho = interpolate(files_center, 'rho',size_center, 'center')
cz = interpolate(files_center, 'c1', size_center, 'center')
cb = interpolate(files_center, 'c2', size_center, 'center')

rho = interpolate(files_outer_core, 'rho',size_outer_core, 'outer_core')
cz = interpolate(files_outer_core, 'c1', size_outer_core, 'outer_core')
cb = interpolate(files_outer_core, 'c2', size_outer_core, 'outer_core')


# -------------------- Генерация конфигурационного файла --------------------
template = ""
with open("earth_template.conf") as f:
    template = f.read()

new_conf = template.format(
    dt                         = f"dt = {dt}",
    steps                      = f"steps = {steps}",
    center_size        = f"size = {size_x}, {size_y}, 1",
    outer_core_size    = f"size = {x_n1}, {y_n1}, {z_n1}",
    center_origin      = f"origin = {origin_x}, {origin_y}",
    center_spacing     = f"{h_R}",
    center_compression = f"compression = {compression}",
    center_gauss_w     = f"gauss_w = {gauss_w}",
    source_coords       = f"coords = {pos_x}, {pos_y}, 0",
    external_size      = f"size = {x_n2}, {y_n2}, {z_n2}",
    receivers_B_size= f"size = {size_recievers[0]}, {size_recievers[1]}, {size_recievers[2]}",
    save                       = f"save = {fr_save}",
    receivers_A_size  = f"size = {size_recievers_rad[0]}, {size_recievers_rad[1]}, {size_recievers_rad[2]}"
)

with open("earth.conf", 'w') as f:
    f.write(new_conf)



template = ""
with open("core_contact_template.cfg") as f:
    template = f.read()

new_conf = template.format(
    outer_core_size    = f"size = {x_n1}, {y_n1}, 1",
    external_size      = f"size = {x_n2}, {y_n2}, 1",
)

with open("core_contact.cfg", 'w') as f:
    f.write(new_conf)




# -------------------- Для постинтерполяции --------------------
filename_input_post_interpolation = "input-post_interpolation.txt"
file_input_post_interpolation  = "filename ghost direction size_x size_y size_z\n"  # генерация входного файла для постынтерполяции
file_input_post_interpolation += f"forward_center_external.txt 1 Y0 {x_n} {y_n} {z_n}\n"
file_input_post_interpolation += f"backward_center_external.txt 0 external_to_center {size_x} {size_y} 1\n"

with open(filename_input_post_interpolation, "w") as f:
    f.write(file_input_post_interpolation)

