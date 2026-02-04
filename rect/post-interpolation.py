import numpy as np
import shutil

def color_tf(condition):
    return f"\033[3{1 + int(condition)}m{condition}\033[0m"


# определениекакие ghost узлы должны быть
def get_ghost_points(direction, size):
    x_ghost_ind       = None
    y_ghost_ind       = None
    z_ghost_ind       = None
    size_rewrite      = None
    direction_rewrite = None  # 0 = x, 1 = y. Вдоль какой оси надо переинтерполировать
    if direction == "X0":
        x_ghost_ind = [-2, -1]
        y_ghost_ind = [i for i in range(size[1])]
        z_ghost_ind = [i for i in range(size[2])]
        size_rewrite = size[1]
        direction_rewrite = 1
    elif direction == "X1":
        x_ghost_ind = [size[0], size[0] + 1]
        y_ghost_ind = [i for i in range(size[1])]
        z_ghost_ind = [i for i in range(size[2])]
        size_rewrite = size[1]
        direction_rewrite = 1
    elif direction == "Y0":
        x_ghost_ind = [i for i in range(size[0])]
        y_ghost_ind = [-2, -1]
        z_ghost_ind = [i for i in range(size[2])]
        size_rewrite = size[0]
        direction_rewrite = 0
    elif direction == "Y1":
        x_ghost_ind = [i for i in range(size[0])]
        y_ghost_ind = [size[1], size[1] + 1]
        z_ghost_ind = [i for i in range(size[2])]
        size_rewrite = size[0]
        direction_rewrite = 0
    else:
        raise Exception(f"post-interpolation.py    New direction = {direction}")
    
    return x_ghost_ind, y_ghost_ind, z_ghost_ind, size_rewrite, direction_rewrite

# Определение количества слоев для переинтерполяции 
# для одинакового размера боковых сеток. 2D случай
# size - размер сетки, в которую инетрполируются значения
# direction - сторона, по которой производилась сшивка
# возвращает количество слоев, которые нужно перезаписать с конца
def layers_to_rewrite_2d(dir_path, filename, direction, size):
    # print()
    # print(filename)
    # print(direction)
    # print(size)
    fdata = 0
    with open(dir_path + filename) as f:
        fdata = f.readlines()

    x_ghost_ind, y_ghost_ind, z_ghost_ind, size_rewrite, direction_rewrite = get_ghost_points(direction, size)

    # print(f"x_ghost_ind: \n{x_ghost_ind}")
    # print(f"y_ghost_ind: \n{y_ghost_ind}")

    points = np.full((len(x_ghost_ind), len(y_ghost_ind)), 0)
    # print(f"points: \n{points}")

    N = int(fdata[2])
    for i in range(N):
        row = fdata[i + 3].split(' ')
        x_i = int(row[0])
        y_i = int(row[1])
        points[x_ghost_ind.index(x_i), y_ghost_ind.index(y_i)] = 1

    # print(f"points: \n{points}")
    # print(np.where(points == 0))
    # print(np.sum(points == 0))

    if np.sum(points == 0) == 0:
        return 0
    else:
        return size_rewrite - np.min(np.where(points == 0)[direction_rewrite])


# Переинтерполяция
# добавление недостающих ghost узлов
# для одинакового размера боковых сеток. Сшивка по оси Y. 2D случай
# задаем количество слоев от внешней границы, которые надо перезаписать
def my_interpolation_2d(dir_path, filename_in, direction, size):
    filename_out = f"update-{filename_in}"

    number_of_layers = layers_to_rewrite_2d(dir_path, filename_in, direction, size)
    if number_of_layers == 0:
        shutil.copy(dir_path + filename_in, dir_path + filename_out)
        return filename_out
    
    number_of_points = -1  # количество ghost узлов, вычисляется дальше

    fdata = 0
    with open(dir_path + filename_in) as f:
        fdata = f.readlines()
    # print(fdata)

    x_ghost_ind, y_ghost_ind, z_ghost_ind, size_rewrite, direction_rewrite = get_ghost_points(direction, size)

    if direction_rewrite == 0:
        # пока выбрасываем исключение, так как такой случай не встречался
        raise Exception("Новый случай неправильной интерполяции в 2d")

    number_of_points = len(x_ghost_ind) * len(y_ghost_ind)

    write_data = [0] * 3
    write_data[0] = fdata[0]
    write_data[1] = fdata[1]
    write_data[2] = f"{number_of_points}\n"

    N = int(fdata[2])
    for i in range(N):
        row = fdata[i + 3].split(' ')
        coord_i = int(row[direction_rewrite])
        # x_i = int(row[0])
        # y_i = int(row[1])
        
        # копируем имеющуюся интерполяцию
        if size[direction_rewrite] - coord_i - number_of_layers > 0:
            # print(x_i, y_i)
            write_data.append(fdata[i + 3])
    
    # добавляем нужное количество слоев. 2 слоя по x, number_of_layer слоев по y
    if direction_rewrite == 1:
        for i in range(2):
            for j in range(number_of_layers):
                if direction == "X1":
                    x_i = size[0] + i
                    y_i = size[1] - j - 1
                    x_f = x_i - size[0] + 1
                    y_f = y_i
                elif direction == "X0":
                    x_i = -i - 1
                    y_i = size[1] - j - 1
                    x_f = size[0] - 1 + x_i
                    y_f = y_i
                else:
                    raise Exception("Новая проблема в интерполяции")
                s = f"{x_i} {y_i} 1 {x_f} {y_f} 1.0 \n"
                # print(s)
                write_data.append(s)
    # добавляем нужное количество слоев. number_of_layer слоя по x, 2 слоев по y
    elif direction_rewrite == 0:
        # пока выбрасываем исключение, так как такой случай не встречался
        raise Exception("Новый случай неправильной интерполяции в 2d")

    # запись
    with open(dir_path + filename_out, "w") as f:
        f.writelines(write_data)
    
    return filename_out


# переинтерполяция в 3d
# точки, которых не хватает, интерполируем как в 2d случае
# для этого копируем интерполяцию из вспомогательных файлов для точки с нужными координатами x y
def my_interpolation_3d(dir_path, filename_in, ghost, direction, size, filename_layer):
    filename_out = f"update-{filename_in}"
    # чтение данных из файла
    fdata_in = 0
    with open(dir_path + filename_in) as f:
        fdata_in = f.readlines()

    dimension = int(fdata_in[1][0])
    if dimension != 3:
        raise Exception("Ошибка при 3d интерполяции")

    if ghost == "1":
        # индексы ghost узлов, которые должны быть
        x_ghost_ind, y_ghost_ind, z_ghost_ind, size_rewrite, direction_rewrite = get_ghost_points(direction, size)
    elif ghost == "0":
        if direction == "external_to_center":
            x_ghost_ind = [0, 1, size[0] - 2, size[0] - 1]
            y_ghost_ind = [0, 1, size[1] - 2, size[1] - 1]
            z_ghost_ind = [i for i in range(size[2])]
        else:
            raise Exception(f"New direction = {direction}")
    else:
        raise Exception(f"new ghost = {ghost}")

    # ghost узлы, которые есть в файле с интерполяцией
    points = np.full((len(x_ghost_ind), len(y_ghost_ind), len(z_ghost_ind)), 0)

    N = int(fdata_in[2])
    for i in range(N):
        row = fdata_in[i + 3].split(' ')
        x_i = int(row[0])
        y_i = int(row[1])
        z_i = int(row[2])
        
        if ghost == "1":
            points[x_ghost_ind.index(x_i), y_ghost_ind.index(y_i), z_ghost_ind.index(z_i)] = 1
        # нужна такая проверка, т.к. rect интерполирует больше точек, чем нужно
        # Это не страшно, пусть будут лишние точки, главное чтобы все нужные точки интерполировались (которые проверяются)
        elif ghost == "0" and direction == "external_to_center":
            if x_i in x_ghost_ind and y_i in y_ghost_ind and z_i in z_ghost_ind:
                points[x_ghost_ind.index(x_i), y_ghost_ind.index(y_i), z_ghost_ind.index(z_i)] = 1
        else:
            raise Exception("Ошибка в интерполяции")

    # print(f"points: \n{points}")
    # # добавляем недостающие точки, если нужно
    if np.sum(points == 0) != 0:
        # чтение соответсвующего файла с 2d интерполяцией
        fdata_layer = ''
        with open(dir_path + "update-" + filename_layer) as f:
            fdata_layer = f.readlines()
        # хранятся номера строк, в которых в fdata_layer лежат строки с интерполяцией точек с координатами x y
        points_layer = np.full((len(x_ghost_ind), len(y_ghost_ind)), 0)
        if int(fdata_layer[1][0]) != 2:
            raise Exception("Ошибка с размерностью")
        N_layer = int(fdata_layer[2])
        for i in range(N_layer):
            row = fdata_layer[i + 3].split(' ')
            x_i = int(row[0])
            y_i = int(row[1])

            if ghost == "1":
                points_layer[x_ghost_ind.index(x_i), y_ghost_ind.index(y_i)] = i + 3
            # нужна такая проверка, т.к. rect интерполирует больше точек, чем нужно
            # Это не страшно, пусть будут лишние точки, главное чтобы все нужные точки интерполировались (которые проверяются)
            elif ghost == "0" and direction == "external_to_center":
                if x_i in x_ghost_ind and y_i in y_ghost_ind:
                    points_layer[x_ghost_ind.index(x_i), y_ghost_ind.index(y_i)] = i + 3
            else:
                raise Exception("Ошибка в интерполяции")
            
        
        # добавление недостающих точек
        # print("x_ghost_ind\n", x_ghost_ind)
        # print("y_ghost_ind\n", y_ghost_ind)
        # print("points_layer\n", points_layer)
        num_points = int(fdata_in[2])  # текущее количество записанных точек
        ind_to_add = np.where(points == 0)
        # print("ind_to_add\n", ind_to_add)
        for i in range(len(ind_to_add[0])):
            # print(ind_to_add[0][i], ind_to_add[1][i])
            # print(x_ghost_ind[ind_to_add[0][i]], y_ghost_ind[ind_to_add[1][i]], z_ghost_ind[ind_to_add[2][i]])
            # print(points_layer[ind_to_add[0][i], ind_to_add[1][i]])
            # print(fdata_layer[points_layer[ind_to_add[0][i], ind_to_add[1][i]]])

            x_i = x_ghost_ind[ind_to_add[0][i]]
            y_i = y_ghost_ind[ind_to_add[1][i]]
            z_i = z_ghost_ind[ind_to_add[2][i]]

            row_layer = fdata_layer[points_layer[ind_to_add[0][i], ind_to_add[1][i]]].split(' ')
            # print(row_layer)
            if int(row_layer[0]) != x_i or int(row_layer[1]) != y_i:
                raise Exception("Ошибка в индексах")
            num_points_interpolation = int(row_layer[2])

            # добавление нужной координаты z, формирование новой строки
            new_row = f"{row_layer[0]} {row_layer[1]} {str(z_i)} {row_layer[2]}"
            for j in range(num_points_interpolation):
                new_row += f" {row_layer[3 + 3 * j]} {row_layer[4 + 3 * j]} {str(z_i)} {row_layer[5 + 3 * j]}"
            new_row += " \n"

            fdata_in.append(new_row)
            num_points += 1

        fdata_in[2] = f"{num_points}\n"

    # Проверка
    if int(fdata_in[2]) < len(x_ghost_ind) * len(y_ghost_ind) * len(z_ghost_ind):
        raise Exception(f"Не все точки интерполированы. {int(fdata_in[2])} {len(x_ghost_ind) * len(y_ghost_ind) * len(z_ghost_ind)}")
    
    # запись
    with open(dir_path + filename_out, "w") as f:
        f.writelines(fdata_in)

    return filename_out


# проверка, что все ghost узлы интерполируются
def check_interpolation(dir_path, filename, ghost, direction, size):
    # чтение данных из файла
    fdata = 0
    with open(dir_path + filename) as f:
        fdata = f.readlines()

    dimension = int(fdata[1][0])
    points = None

    if ghost == "1":
        # индексы ghost узлов, которые должны быть
        x_ghost_ind, y_ghost_ind, z_ghost_ind, size_rewrite, direction_rewrite = get_ghost_points(direction, size)

        # ghost узлы, которые есть в файле с интерполяцией
        if dimension == 2:
            points = np.full((len(x_ghost_ind), len(y_ghost_ind)), 0)
        elif dimension == 3:
            points = np.full((len(x_ghost_ind), len(y_ghost_ind), len(z_ghost_ind)), 0)
        else:
            raise Exception(f"New dimension = {dimension}")
        N = int(fdata[2])
        for i in range(N):
            row = fdata[i + 3].split(' ')
            
            if dimension == 2:
                x_i = int(row[0])
                y_i = int(row[1])
                points[x_ghost_ind.index(x_i), y_ghost_ind.index(y_i)] = 1
            elif dimension == 3:
                x_i = int(row[0])
                y_i = int(row[1])
                z_i = int(row[2])
                points[x_ghost_ind.index(x_i), y_ghost_ind.index(y_i), z_ghost_ind.index(z_i)] = 1
            else:
                raise Exception(f"New dimension = {dimension}")
    elif ghost == "0":
        # интерполяция из внешней сетки в центральную
        # на самом деле это не ghost узлы, но по-сути, они выполняют их функцию
        # должны быть внешние два слоя узлов по осям x и y, но могут быть и лишние точки
        if direction == "external_to_center":
            x_ind = [0, 1, size[0] - 2, size[0] - 1]
            y_ind = [0, 1, size[1] - 2, size[1] - 1]
            z_ind = [i for i in range(size[2])]
        else:
            raise Exception(f"New direction = {direction}")
        
        if dimension == 2:
            points = np.full((len(x_ind), len(y_ind)), 0)
        elif dimension == 3:
            points = np.full((len(x_ind), len(y_ind), len(z_ind)), 0)
        else:
            raise Exception(f"New dimension = {dimension}")
        
        N = int(fdata[2])
        for i in range(N):
            row = fdata[i + 3].split(' ')
            
            if dimension == 2:
                x_i = int(row[0])
                y_i = int(row[1])
                if x_i in x_ind and y_i in y_ind:
                    points[x_ind.index(x_i), y_ind.index(y_i)] = 1
            elif dimension == 3:
                x_i = int(row[0])
                y_i = int(row[1])
                z_i = int(row[2])
                if x_i in x_ind and y_i in y_ind and z_i in z_ind:
                    points[x_ind.index(x_i), y_ind.index(y_i), z_ind.index(z_i)] = 1
            else:
                raise Exception(f"New dimension = {dimension}")

        

    # print(f"points: \n{points}")
    if np.sum(points == 0) != 0:
        print(f"{filename}. Количество недобавленных точек: {np.sum(points == 0)}", color_tf(False))
        # print(points)
        return False
    else:
        print(f"{filename}. Все ОК", color_tf(True))
        return True



# параметры
dir_path = './interpolation/'

# -------------------- Переинтерполяция вспомогательного слоя layer --------------------
# чтение файлов для проверки интерполяции
files_interpolation_layer = []
fdata = ''
with open("input-post_interpolation.txt", "r") as f:
    fdata = f.readlines()
for row in fdata[1:]:
    tmp = list(row[:-1].split(" "))
    for i in range(3, 6, 1):
        tmp[i] = int(tmp[i])
    files_interpolation_layer.append(tmp)

for row in files_interpolation_layer:
    filename_in = row[0]
    ghost       = row[1]
    direction   = row[2]
    size        = row[3:6]

    res = check_interpolation(dir_path, filename_in, ghost, direction, size)
    if not(res):
        raise Exception("Problem with interpolation. See post-interpolation.py")
