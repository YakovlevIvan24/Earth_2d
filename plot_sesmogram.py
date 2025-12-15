import matplotlib.pyplot as plt
import pandas as pd
from collections import defaultdict
import numpy as np
import os

def compute_derivative(file):

    if not os.path.exists(file):
        print(file + ' not found')
        return


    df = pd.read_csv(file, sep='\s+')
    colomns_names = df.columns[1:]

    dt = 0.002


    for col in colomns_names:
        d = np.array(df[col])
        g = np.copy(d)
        g[1:-1] = -d[0:-2] + d[2:]
        g *= 1.0 / 2 / dt
        df[f'{col}_deriv'] = g


    output_file =  os.path.basename(file).replace('.txt','') + '_derivative.txt'
    deriv_cols = ['#T'] + [f'{col}_deriv' for col in colomns_names]
    df[deriv_cols].to_csv(output_file, sep='\t', index=False, header=True, float_format='%.6e')

    print(f"Derivatives saved to {output_file}")


files = ['rect_A_vx.txt', 'rect_A_vy.txt', 'rect_B_vx.txt', 'rect_B_vy.txt']


for file in files:
    compute_derivative(file)


def plot_seismogram(rect_file, specfem_file, pic):

    rho = 1500
    c = 2000
    h = 800
    magic = c**2 * rho * 2 * np.pi / h**2
    print(f'magic = {magic}')
    scale = 1e8
    rect_scale = scale 
    specfem_scale = scale*magic
    err_gap = 0.3
    df_rect = pd.read_csv(rect_file, sep="\s+")
    receivers = df_rect.columns[1:]

    df_specfem = pd.read_csv(specfem_file, sep='\s+', names=list(df_rect.columns), header=None)
    
    err = (rect_scale * df_rect - specfem_scale * df_specfem).abs()
    

    ids = defaultdict(int, {name: i+1 for (i, name) in enumerate(receivers)})
    plt.figure(figsize=(15, 8))
    plt.plot([], [], color='red', linewidth=1, label='rect')
    plt.plot([], [], color='blue', linewidth=1, label='specfem')
    plt.plot([], [], color='green', linewidth=1, label='err')
    
    for name in df_rect.columns[1:]:
        plt.plot(df_rect.iloc[:,0].to_numpy(), rect_scale * df_rect[name].to_numpy() + ids[name], linewidth=1, color='red') # пофиксить
        plt.plot(df_rect.iloc[:,0].to_numpy(), specfem_scale * df_specfem[name].to_numpy() + ids[name], linewidth=1, color='blue')
        plt.plot(df_rect.iloc[:,0].to_numpy(), err[name].to_numpy() + ids[name] - err_gap, linewidth=1, color='green')
    
    plt.xlabel('Time, s')
    plt.ylabel('Receiver id')
    # plt.title('')
    plt.legend(loc='upper right')

    plt.savefig(pic)

    plt.show()

specfem_files = 'specfem_project/DATA/specfem_vx.txt'

plot_seismogram('rect_A_vx_derivative.txt', 'specfem_project/DATA/specfem_vx.txt', 'A_vx.png')
plot_seismogram('rect_A_vy_derivative.txt', 'specfem_project/DATA/specfem_vz.txt', 'A_vy.png')
plot_seismogram('rect_B_vx_derivative.txt', 'specfem_project/DATA/specfem_vx_rad.txt', 'B_vx.png')
plot_seismogram('rect_B_vy_derivative.txt', 'specfem_project/DATA/specfem_vz_rad.txt', 'B_vy.png')