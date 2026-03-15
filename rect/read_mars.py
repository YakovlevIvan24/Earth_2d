import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator
import matplotlib.pyplot as plt


def interpolate(files,val, size, name):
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
    R = 3389.500 * 1e3
    df['radius'] = R - df['radius'] 
    phi_base = np.linspace(0, 2*np.pi, 50, endpoint=False)
    phi = np.concatenate([phi_base, [2*np.pi]])

    radius = df['radius'].to_numpy()
    radius, unique_idx = np.unique(radius, return_index=True)

    value = df[val].iloc[unique_idx] .to_numpy()
    n_r = radius.shape[0]
    r = np.linspace(0,1,n_r+1)
    R_max = max(radius)
    R_grid, Theta_grid= np.meshgrid(radius,phi[:-1], indexing='ij')
    value_grid_base, _= np.meshgrid(value,phi[:-1], indexing='ij')

    value_grid = np.column_stack([value_grid_base, value_grid_base[:, 0]])
    interp = RegularGridInterpolator(
        (radius, phi),
        value_grid,
        bounds_error=False,
        fill_value=np.nan
    )


    def get_mesh_grid(files, size):
            file_x, file_y, file_z = files
            x = np.fromfile(file_x, dtype=np.float32).reshape(size, order='C')
            y = np.fromfile(file_y, dtype=np.float32).reshape(size, order='C')
            z = np.fromfile(file_z, dtype=np.float32).reshape(size, order='C')
            return x,y,z

    x,y,z = get_mesh_grid(files, size)

    r_new = np.sqrt(x**2 + y**2)
    theta_new = np.arctan2(y,x)
    theta_new = np.where(theta_new < 0, theta_new + 2*np.pi, theta_new)


    points = np.column_stack([r_new.ravel(), theta_new.ravel()])

    val_new = interp(points).reshape(size)
    
    # assert np.any(np.isnan(val_new))

    if np.any(np.isnan(val_new)):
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


files_external = ['grids/x_external.bin', 'grids/y_external.bin', 'grids/z_external.bin']
size_external = (44,181)

# rho = interpolate(files_external, 'rho',size_external, 'external')
# cz = interpolate(files_external, 'c1', size_external, 'external')
# cb = interpolate(files_external, 'c2', size_external, 'external')

# rho = interpolate(files_external, 'rho',size_external, 'external')
# cz = interpolate(files_external, 'c1', size_external, 'external')
# cb = interpolate(files_external, 'c2', size_external, 'external')