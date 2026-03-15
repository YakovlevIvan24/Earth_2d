import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from typing import List
from scipy.interpolate import RegularGridInterpolator
import json




# def interpolate(files, val, size, name):

#     file = 'PREM_ANISOTROPIC.csv'
#     colums_names = ['radius','density','Vpv','Vsv','Q-kappa','Q-mu','Vph','Vsh','eta']
#     df = pd.read_csv(file, names=colums_names)
#     df['Vp'] = np.sqrt(df['Vpv']**2 + df['Vph']**2)
#     df['Vs'] = np.sqrt(df['Vsv']**2 + df['Vsh']**2)

#     phi = np.linspace(0,2*np.pi, 50, endpoint=False)




#     radius = df['radius'].to_numpy()
#     radius, unique_idx = np.unique(radius, return_index=True)
#     value = df[val].iloc[unique_idx] .to_numpy()

#     n_r = radius.shape[0]
#     r = np.linspace(0,1,n_r+1)
#     R_max = max(radius)

#     R_grid, Theta_grid= np.meshgrid(radius, phi, indexing='ij')
#     value_grid, _= np.meshgrid(value, phi, indexing='ij')
#     # rho_grid = np.tile(rho[:, None], (1, len(phi)))


#     interp = RegularGridInterpolator(
#         (radius, phi),
#         value_grid,
#         bounds_error=False,
#     )





#     def get_mesh_grid(files, size):
#         file_x, file_y, file_z = files
#         x = np.fromfile(file_x, dtype=np.float32).reshape(size, order='C')
#         y = np.fromfile(file_y, dtype=np.float32).reshape(size, order='C')
#         z = np.fromfile(file_z, dtype=np.float32).reshape(size, order='C')
#         return x,y,z

#     x,y,z = get_mesh_grid(files, size)

#     r_new = np.sqrt(x**2 + y**2)
#     theta_new = np.arctan2(y,x)
#     theta_new = np.mod(theta_new, 2*np.pi)

#     points = np.column_stack([r_new.ravel(), theta_new.ravel()])


#     rho_new = interp(points).reshape(size)

#     # fig = plt.figure()

#     # ax = fig.add_subplot(1,1,1, projection='polar')
#     # c = plt.pcolormesh(theta_new,r_new, rho_new)
#     # plt.colorbar(c, label='dencity')
#     # plt.show()

#     rho_new.flatten().astype('f').tofile('grids/' + val + '_' + name + '.bin')









import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from typing import List
from scipy.interpolate import RegularGridInterpolator
import json




def interpolate(files, val, size, name):

    file = 'PREM_ANISOTROPIC.csv'
    colums_names = ['radius','density','Vpv','Vsv','Q-kappa','Q-mu','Vph','Vsh','eta']
    df = pd.read_csv(file, names=colums_names)
    df['Vp'] = np.sqrt(df['Vpv']**2 + df['Vph']**2)
    df['Vs'] = np.sqrt(df['Vsv']**2 + df['Vsh']**2)

    phi_base = np.linspace(0, 2*np.pi, 50, endpoint=False)
    phi = np.concatenate([phi_base, [2*np.pi]])

    radius = df['radius'].to_numpy()
    radius, unique_idx = np.unique(radius, return_index=True)
    value = df[val].iloc[unique_idx] .to_numpy()

    n_r = radius.shape[0]
    r = np.linspace(0,1,n_r+1)
    R_max = max(radius)

    R_grid, Theta_grid= np.meshgrid(radius, phi[:-1], indexing='ij')
    value_grid_base, _= np.meshgrid(value, phi[:-1], indexing='ij')
    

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

    rho_new = interp(points).reshape(size)
    
    if np.any(np.isnan(rho_new)):
        rho_flat = rho_new.ravel()

        for nan_idx in np.where(np.isnan(rho_flat))[0]:

            if nan_idx + 1 < len(rho_flat) and not np.isnan(rho_flat[nan_idx + 1]):
                rho_flat[nan_idx] = rho_flat[nan_idx + 1]
            elif nan_idx > 0 and not np.isnan(rho_flat[nan_idx - 1]):
                rho_flat[nan_idx] = rho_flat[nan_idx - 1]

            elif np.any(~np.isnan(rho_flat)):
                valid_idx = np.where(~np.isnan(rho_flat))[0][0]
                rho_flat[nan_idx] = rho_flat[valid_idx]
        
        rho_new = rho_flat.reshape(size)

    fig = plt.figure()

    ax = fig.add_subplot(1,1,1)
    c = ax.pcolormesh(x, y, rho_new)
    plt.colorbar(c, label='dencity')
    plt.show()
    # if val == "Vs":
    #     rho_new[rho_new < 1e2] = 1e2
    rho_new.flatten().astype('f').tofile('grids/' + val + '_' + name + '.bin')
    return rho_new
