import numpy as np
import json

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

dt_hierarchy = params['t_rect_hierarchy']
steps_hierarchy = params['n_steps_rect_hierarchy']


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


size_x = int(lg / h_lg) + 1
size_y = int(w / h_w) + 1
# делаем число нечетным
size_x += (size_x + 1) % 2
size_y += (size_y + 1) % 2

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


size_center = (size_y, size_x)
files_center = ['grids/x_center.bin', 'grids/y_center.bin', 'grids/z_center.bin']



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
# R = R_outer_core
pos_x, pos_y = 0, r.mean() - 1500000

Theta = np.linspace(0, 2*np.pi, len(r))








# верхняя окружность, здесь учитывается топография
def Q3(t: float) -> tuple[np.ndarray[np.float64], np.ndarray[np.float64]]:
    
    # rshape = (2, N) -> (r, theta)
    
    if np.isscalar(t):
        idx = np.argmin(np.abs(2*np.pi*t - Theta))
    else:
        idx = np.array([np.argmin(np.abs(2*np.pi*v - Theta)) for v in t])


    theta_param = 2*np.pi * t 
    r_outer = r[idx]
    print(f'{r_outer.shape=}')
    ans = r_outer * np.array([np.cos(theta_param), np.sin(theta_param)])
    print(f'q3: {np.array([r_outer, theta_param]).shape=} ')

    return np.array([r_outer, theta_param])




# -------------------- Внешняя сетка --------------------
from collections.abc import Callable
from numpy.typing import NDArray


def create_circle_patch(x: np.ndarray):
    _, n_r, n_theta = x.shape

    x_fine = np.empty((2, 2*n_r-1, 2*n_theta-1), dtype=x.dtype)
    x_fine[:, ::2, ::2] = x
    x_fine[:, ::2, 1::2] = (x[:, :, :-1] + x[:, :, 1:]) / 2
    x_fine[:, 1::2, ::2] = (x[:, :-1, :] + x[:, 1:, :]) / 2

    
    x_fine[:, 1::2, 1::2] = (x[:, :-1, :-1] + x[:, :-1, 1:] + x[:, 1:, :-1] + x[:, 1:, 1:]) / 4

    return x_fine


def create_layer(r_vec:np.ndarray, ntheta, h):
    # shape = (nr, ntheta) -> (r, theta)

    r = r_vec


    x = np.empty((0, ntheta))
    y = np.empty((0, ntheta))

    r_curr = r_vec.copy()


    R_max = np.max(r[0])
    R_min = np.min(r[0])
    N = int((R_max - R_in) / h)
    # N = 10
    print(f'{N=}')
    n2 = int(0.5 *
        N * (R_min - R_in)
        / (R_max - R_in + N * h)
    )
    # n2 = 10
    inner = R_min - n2 * h
    print(f'{n2=}')
    T = np.linspace(0, 1, n2+1)
    for t in T:
        r_curr[0,:] = (1-t)*r[0,:] + t*inner
        x1 = r_curr[0]*np.cos(r_curr[1])
        y1 = r_curr[0]*np.sin(r_curr[1])
        x = np.vstack((x, x1.reshape(1,-1)))
        y = np.vstack((y, y1.reshape(1,-1)))


    min_r = np.min(r[0])
    new_outer = inner
    
    # topo.shape = (layers*r.shape[0], 2) -> (r,theta)
    #                                        (r,theta)

    z = np.full_like(x,0)

    return new_outer, x,y,z

x_ph = None
def create_ring(outer: Callable[[np.ndarray], np.ndarray] | float,  inner:np.ndarray, ntheta, h) -> tuple[np.ndarray, np.ndarray]:
    if callable(outer):
        global x_ph
        t = np.linspace(0, 1, ntheta)
        outer_r = outer(t)
        print(f'{ntheta}')
        print(f'{outer_r.shape=}')
        new_outer, x_out,y_out, _ = create_layer(outer_r, ntheta, h)
        print(f'{x_out.shape=}')
        # x_patch, y_patch = create_circle_patch(outer_r, h_R)
        # z_patch = np.zeros_like(x_patch)
        points = np.stack((x_out, y_out), axis=0)
        print(f'{points.shape=}')
        # x_patch, y_patch = create_circle_patch(points)
        points_patch = create_circle_patch(points)
        x_patch = points_patch[0]
        y_patch = points_patch[1]
        z_patch = np.zeros_like(x_patch)
        
        x_ph = points_patch.shape
        np.array(x_patch).astype('f').tofile('grids/x_patch.bin')
        np.array(y_patch).astype('f').tofile('grids/y_patch.bin')
        np.array(z_patch).astype('f').tofile('grids/z_patch.bin')
        print(f'{x_patch.shape=}')
        x_in, y_in, _ = create_ring(new_outer, inner, ntheta, h)
        x = np.vstack((x_out, x_in[1:])) #  slice removes duplicated layer 
        y = np.vstack((y_out, y_in[1:]))
        z = np.zeros_like(x)


    elif isinstance(outer, float):
        
        thickness = outer - inner
        n1 = int(thickness / h) + 1
        print(f'{n1=}')
        r = np.linspace(0, 1, n1)
        theta = np.linspace(0, 2*np.pi, ntheta)

        r_grid, Theta_grid = np.meshgrid(r,theta, indexing='ij')

        
        R_grid = (1 - r_grid) * outer + r_grid * inner
        
        
        x = R_grid * np.cos(Theta_grid)
        y = R_grid * np.sin(Theta_grid)    
        z = np.full_like(x, 0)
   

    return x, y, z

def orient_for_rect(x: np.ndarray, y: np.ndarray, z: np.ndarray):
    return (
        np.flip(x, axis=(0, 1)),
        np.flip(y, axis=(0, 1)),
        np.flip(z, axis=(0, 1)),
    )
        
# -------------------- Внешняя сетка --------------------




R_middle = (R + R_in) / 2
x_n = 4*size_x + 1  # шаг по окружности
y_n = int((R - R_in) / h_R * R/R_outer_core) + 1            # шаг по радиусу

ntheta = x_n


#------------------- Mantle ---------------------------
x_mantle,y_mantle,z_mantle = create_ring(Q3, R_outer_core, ntheta, h_R)
x_mantle, y_mantle, z_mantle = orient_for_rect(
    x_mantle, y_mantle, z_mantle
)

print(f'{x_mantle.shape = }')


np.array(x_mantle).astype('f').tofile('grids/x_external.bin')
np.array(y_mantle).astype('f').tofile('grids/y_external.bin')
np.array(z_mantle).astype('f').tofile('grids/z_external.bin')


files_external = ['grids/x_external.bin', 'grids/y_external.bin', 'grids/z_external.bin']
size_external = (x_mantle.shape[1], x_mantle.shape[0])







#------------------- Outer core ---------------------------
x_outer_core,y_outer_core,z_outer_core = create_ring(R_outer_core, R_in, ntheta, h_R)
x_outer_core, y_outer_core, z_outer_core = orient_for_rect(
    x_outer_core, y_outer_core, z_outer_core
)

print(f'{x_outer_core.shape = }')



np.array(x_outer_core).astype('f').tofile('grids/x_outer_core.bin')
np.array(y_outer_core).astype('f').tofile('grids/y_outer_core.bin')
np.array(z_outer_core).astype('f').tofile('grids/z_outer_core.bin')

size_outer_core = (x_outer_core.shape[1], x_outer_core.shape[0])
files_outer_core = ['grids/x_outer_core.bin', 'grids/y_outer_core.bin', 'grids/z_outer_core.bin']




# -------------------- Создание сеток recievers --------------------


# Приёмники на поверхности Земли от 5 до 180 градусов с шагом 1 градус

closest_x = []
closest_y = []

receiver_degrees = 90 - np.arange(40, 60, 5) # угол отсчитываем от вертикали
t = receiver_degrees / 360.0

r_rec, theta_rec = Q3(t)
x_rec, y_rec = r_rec * np.cos(theta_rec), r_rec * np.sin(theta_rec)

for xr, yr in zip(x_rec, y_rec):
    dist2 = (x_mantle - xr)**2 + (y_mantle - yr)**2
    idx = np.unravel_index(np.argmin(dist2), dist2.shape)
    closest_x.append(x_mantle[idx])
    closest_y.append(y_mantle[idx])

closest_x = np.asarray(closest_x)
closest_y = np.asarray(closest_y)
z_res = np.zeros_like(closest_x)

size_recievers_rad = (1, len(closest_x), 1)


# Основные приёмники A
np.array(closest_x).astype('f').tofile("./grids/x_receivers_A.bin")
np.array(closest_y).astype('f').tofile("./grids/y_receivers_A.bin")
np.array(z_res).astype('f').tofile("./grids/z_receivers_A.bin")


# -------------------- Создание файлов с параметрами среды --------------------






# -------------------- Генерация конфигурационного файла --------------------
template = ""
with open("earth_template.conf") as f:
    template = f.read()
print(f'{x_ph=}')
new_conf = template.format(
    dt                         = f"dt = {dt_hierarchy}",
    steps                      = f"steps = {steps_hierarchy}",
    center_size        = f"size = {size_x}, {size_y}, 1",
    outer_core_size    = f"size = {x_outer_core.shape[1]}, {x_outer_core.shape[0]}, 1",
    center_origin      = f"origin = {origin_x}, {origin_y}",
    center_spacing     = f"{h_R}",
    center_compression = f"compression = {compression}",
    center_gauss_w     = f"gauss_w = {gauss_w}",
    source_coords       = f"coords = {pos_x}, {pos_y}, 0",
    external_size      = f"size = {x_mantle.shape[1]}, {x_mantle.shape[0]}, 1",
    save                       = f"save = {fr_save}",
    receivers_A_size  = f"size = {size_recievers_rad[0]}, {size_recievers_rad[1]}, {size_recievers_rad[2]}",
    x_patch_size      = f'size = {x_ph[2]}, {x_ph[1]}, 1',
    source_index =      f'index = {size_x//2 + 1}, {size_y // 2 + 1}, 0'
)

with open("earth.conf", 'w') as f:
    f.write(new_conf)




template = ""
with open("earth_template_no_patch.conf") as f:
    template = f.read()
print(f'{x_ph=}')
new_conf = template.format(
    dt                         = f"dt = {dt}",
    steps                      = f"steps = {steps}",
    center_size        = f"size = {size_x}, {size_y}, 1",
    outer_core_size    = f"size = {x_outer_core.shape[1]}, {x_outer_core.shape[0]}, 1",
    center_origin      = f"origin = {origin_x}, {origin_y}",
    center_spacing     = f"{h_R}",
    center_compression = f"compression = {compression}",
    center_gauss_w     = f"gauss_w = {gauss_w}",
    source_coords       = f"coords = {pos_x}, {pos_y}, 0",
    external_size      = f"size = {x_mantle.shape[1]}, {x_mantle.shape[0]}, 1",
    save                       = f"save = {fr_save}",
    receivers_A_size  = f"size = {size_recievers_rad[0]}, {size_recievers_rad[1]}, {size_recievers_rad[2]}",
    source_index =      f'index = {size_x//2 + 1}, {size_y // 2 + 1}, 0'
)

with open("earth_no_patch.conf", 'w') as f:
    f.write(new_conf)



template = ""
with open("earth_template_no_tr.conf") as f:
    template = f.read()
print(f'{x_ph=}')
new_conf = template.format(
    dt                         = f"dt = {dt}",
    steps                      = f"steps = {steps}",
    center_size        = f"size = {size_x}, {size_y}, 1",
    outer_core_size    = f"size = {x_outer_core.shape[1]}, {x_outer_core.shape[0]}, 1",
    center_origin      = f"origin = {origin_x}, {origin_y}",
    center_spacing     = f"{h_R}",
    center_compression = f"compression = {compression}",
    center_gauss_w     = f"gauss_w = {gauss_w}",
    source_coords       = f"coords = {pos_x}, {pos_y}, 0",
    external_size      = f"size = {x_mantle.shape[1]}, {x_mantle.shape[0]}, 1",
    save                       = f"save = {fr_save}",
    receivers_A_size  = f"size = {size_recievers_rad[0]}, {size_recievers_rad[1]}, {size_recievers_rad[2]}",
    x_patch_size      = f'size = {x_ph[2]}, {x_ph[1]}, 1',
    source_index =      f'index = {size_x//2 + 1}, {size_y // 2 + 1}, 0'
)

with open("earth_no_tr.conf", 'w') as f:
    f.write(new_conf)




template = ""
with open("core_contact_template.cfg") as f:
    template = f.read()

new_conf = template.format(
    outer_core_size    = f"size = {x_outer_core.shape[1]}, {x_outer_core.shape[0]}, 1",
    external_size      = f"size = {x_mantle.shape[1]}, {x_mantle.shape[0]}, 1",
)

with open("core_contact.cfg", 'w') as f:
    f.write(new_conf)




# -------------------- Для постинтерполяции --------------------
filename_input_post_interpolation = "input-post_interpolation.txt"
file_input_post_interpolation  = "filename ghost direction size_x size_y size_z\n"  # генерация входного файла для постынтерполяции
file_input_post_interpolation += f"forward_center_external.txt 1 Y0 {x_n} {y_n} 1\n"
file_input_post_interpolation += f"backward_center_external.txt 0 external_to_center {size_x} {size_y} 1\n"

with open(filename_input_post_interpolation, "w") as f:
    f.write(file_input_post_interpolation)
