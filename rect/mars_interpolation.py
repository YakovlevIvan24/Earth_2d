import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator, interp1d
import matplotlib.pyplot as plt
from typing import List

def interpolate(files:List,val:str, size:tuple, name:str):
    '''
    Создает файлы по с данными Cp Cs Rho из модели Duran
    
    Arguments:
    :files -- массив с файлами сеток
    :val -- any(c1,c2,rho)
    :size -- размер файлов 
    :name -- название сетки
    '''


    datafile = 'Geophysical_model1.nd'
    rows = []


    with open(datafile) as f:
        for line in f:
            if line.startswith('#'):
                continue
            if any(c.isalpha() for c in line):
                continue

            row = list(map(lambda x: 1000*float(x), line.split()))
            rows.append(row)

    df = pd.DataFrame(rows, columns=['radius', 'c1', 'c2', 'rho'])
    R = 3396000
    df['radius'] = R - df['radius'] 


    radius = df['radius'].to_numpy()
    radius, unique_idx = np.unique(radius, return_index=True)

    value = df[val].iloc[unique_idx] .to_numpy()
    interpolator = interp1d(radius, value, kind='linear', bounds_error=False, fill_value=(3000, value[-1]))

    def get_mesh_grid(files, size):
            file_x, file_y, file_z = files
            x = np.fromfile(file_x, dtype=np.float32).reshape(size, order='C')
            y = np.fromfile(file_y, dtype=np.float32).reshape(size, order='C')
            z = np.fromfile(file_z, dtype=np.float32).reshape(size, order='C')
            return x,y,z

    x,y,z = get_mesh_grid(files, size)

    r_new = np.hypot(x,y)

    # r_new = np.sqrt(x**2 + y**2)
    # theta_new = np.arctan2(y,x)
    # theta_new = np.where(theta_new < 0, theta_new + 2*np.pi, theta_new)


    # points = np.column_stack([r_new.ravel(), theta_new.ravel()])

    # val_new = interpolator(points).reshape(size)
    val_new = interpolator(r_new).reshape(size)
    # assert np.any(np.isnan(val_new))

    if np.any(np.isnan(val_new)):
        print('WARNING')
        rho_flat = val_new.ravel()

        for nan_idx in np.where(np.isnan(rho_flat))[0]:

            if nan_idx + 1 < len(rho_flat) and not np.isnan(rho_flat[nan_idx + 1]):
                rho_flat[nan_idx] = rho_flat[nan_idx + 1]
            elif nan_idx > 0 and not np.isnan(rho_flat[nan_idx - 1]):
                rho_flat[nan_idx] = rho_flat[nan_idx - 1]

            elif np.any(~np.isnan(rho_flat)):
                valid_idx = np.where(~np.isnan(rho_flat))[0][0]
                rho_flat[nan_idx] = rho_flat[valid_idx]
        
        val_new = rho_flat.reshape(size)



    val_new[val_new < 1e-1] = 1e2

    val_new.flatten().astype('f').tofile('grids/' + val + '_' + name + '.bin')

    # fig = plt.figure()

    # ax = fig.add_subplot(1,1,1, projection='polar')

    # c = plt.pcolormesh(theta_new,r_new, val_new)

    # plt.colorbar(c)
    # plt.show()


# size_external = (19, 149)


# files_external = ['grids/x_outer_core.bin', 'grids/y_outer_core.bin', 'grids/z_outer_core.bin']

# rho = interpolate(files_external, 'c2',size_external, 'external')
