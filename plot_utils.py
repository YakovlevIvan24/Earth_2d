import matplotlib.pyplot as plt
import pandas as pd
from collections import defaultdict
import numpy as np
import glob
import os
from typing import Optional,List
import pathlib
import re


def proccess_specfem(file:str, columns_names:Optional[List]):
    """
    Process SPECFEM combined data file and save by receiver set and component.
    Input file has columns: #T A1 A2 A3 A4 A5 A6 A7 A8 A9 A10
    Output: specfem_A_vx.txt with same column structure
    """
    data = pd.read_csv(file, sep='\s+')
    
    # Determine component from filename (vx or vz, convert vz to vy)
    if 'vx' in file:
        value = 'vx'
    elif 'vz' in file:
        value = 'vy'  # Convert vz to vy for consistency
    else:
        # Try old method: get from position -6:-4
        value = file[-6:-4]
        if value == 'vz':
            value = 'vy'
    
    # Get receiver set from first column name (A1 -> A, B1 -> B, etc.)
    first_receiver_col = data.columns[1]  # Skip #T column
    receiver_set = first_receiver_col[0]  # First letter: A or B
    
    dir_name = str(pathlib.Path(file).parent)
    output_filename = f'specfem_{receiver_set}_{value}.txt'
    output_path = os.path.join(dir_name, output_filename)
    
    # Save with same column structure
    data.to_csv(output_path, sep=' ', index=False, float_format='%.6e')
    
    print(f"Processed: {file} -> {output_filename}")



def proccess_rect(file_to_read, col=None):

    receiver = os.path.basename(file_to_read).replace('.txt', '')
    df_read = pd.read_csv(file_to_read, sep='\s+')
    dir = pathlib.Path(file_to_read).parent.parent
    if receiver.startswith('A'):
        file_to_write = str(dir) + f'/rect_A_{col}.txt'
    else:
        file_to_write = str(dir) + f'/rect_B_{col}.txt'


    if not os.path.exists(file_to_write):
        df_write = pd.DataFrame()
        df_write['#T'] = df_read['#T']
        
    else:
        df_write = pd.read_csv(file_to_write, sep='\s+')

    df_write[receiver] = df_read[col]
    df_write.to_csv(file_to_write, sep=' ', index=False, float_format="%.6e")
    # print(df_read)


def get_unique_filename(directory, filename):
    """Создает уникальное имя файла, добавляя (1), (2) и т.д. при необходимости"""
    base, ext = os.path.splitext(filename)
    counter = 1
    new_filename = filename
    
    while os.path.exists(os.path.join(directory, new_filename)):
        new_filename = f"{base} ({counter}){ext}"
        counter += 1
    
    return new_filename




files_to_read = sorted(glob.glob('rect/results/point_savers/A*.txt') + glob.glob('rect/results/point_savers/B*.txt'))
print(files_to_read)


def compute_derivative(file):

    if not os.path.exists(file):
        print(file + ' not found')
        return


    df = pd.read_csv(file, sep='\s+')
    colomns_names = df.columns[1:]

    dt = 0.005


    for col in colomns_names:
        d = np.array(df[col])
        g = np.copy(d)
        g[1:-1] = -d[0:-2] + d[2:]
        g *= 1.0 / 2 / dt
        df[f'{col}'] = g

    dir_name = 'data/'
    output_file = dir_name + os.path.basename(file).replace('.txt','') + '_derivative.txt'
    deriv_cols = ['#T'] + [f'{col}' for col in colomns_names]
    df[deriv_cols].to_csv(output_file, sep='\t', index=False, header=True, float_format='%.6e')

    print(f"Derivatives saved to {output_file}")


def load_fortran_data(fortran_file,receiver) -> pd.DataFrame:

    dt = 0.002
    d = np.loadtxt(fortran_file)
    t = d[:, 0]
    
    d_a = d[:, 1]
    d_b = d[:, 2]
    

    g_a = np.copy(d_a)
    g_a[1:-1] = -d_a[0:-2] + d_a[2:]
    g_a *= 1.0 / 2 / dt
    
    g_b = np.copy(d_b)
    g_b[1:-1] = -d_b[0:-2] + d_b[2:]
    g_b *= 1.0 / 2 / dt

    # Todo переписать это
    if receiver == 'A':
        return pd.DataFrame({'#T': t, 'A': -g_a})
    if receiver == 'B':
        return pd.DataFrame({'#T': t, 'B': -g_b})



def plot_seismogram(h,recevier_set, v_component, fortran_file=None):

    rect_file = f'data/{h}/rect/rect_{recevier_set}_{v_component}.txt'
    specfem_file = f'data/{h}/specfem/specfem_{recevier_set}_{v_component}.txt'
    
    rho = 1500
    c = 3000
    magic = c**2 * rho / h**2 * np.pi / 4.1e10
    print(f'magic = {magic}')
    scale = 10e13 
    rect_scale = scale * magic
    specfem_scale = scale 

    df_rect = pd.read_csv(rect_file, sep="\s+")
    receivers = sorted(df_rect.columns[1:], key=lambda x: int(x[1:]))

    df_specfem = pd.read_csv(specfem_file, sep='\s+')

    # df_fortran = None
    # if fortran_file:
    #     df_fortran = load_fortran_data(fortran_file,recevier_set)

    
    # err = (rect_scale * df_rect - scale * df_fortran).abs() # todo починить
    

    ids = defaultdict(int, {name: i+1 for (i, name) in enumerate(receivers)})
    plt.figure(figsize=(15, 8))
    plt.plot([], [], color='red', linewidth=1, label='rect')
    plt.plot([], [], color='blue', linewidth=1, label='specfem')
    plt.plot([], [], color='green', linewidth=1, label='fortran')
    plt.plot([], [], color='black', linewidth=1, label='err')
    
    for i, name in enumerate(receivers):
        plt.plot(df_rect.iloc[:,0].to_numpy(), rect_scale * df_rect[name].to_numpy() + ids[name], linewidth=1, color='red')
        plt.plot(df_rect.iloc[:,0].to_numpy(), specfem_scale * df_specfem[name].to_numpy() + ids[name], linewidth=1, color='blue')
        
        # plt.plot(df_fortran.iloc[:,0].to_numpy(), fortran_scale * df_fortran[recevier_set].to_numpy() + ids[name], linewidth=1, color='green') 
        # plt.plot(df_rect.iloc[:,0].to_numpy(), -err_gap + err[name].to_numpy() + ids[name], linewidth=1, color='black')
    plt.title(recevier_set + '_' + v_component + f', h = {h}')
    
    plt.xlabel('Time, s')
    plt.ylabel('Value')
    plt.legend(loc='upper right')

    png_dir = 'png/'
    os.makedirs(png_dir, exist_ok=True)
    
    unique_filename = get_unique_filename(png_dir, f'{h}/' + recevier_set + '_' + v_component + '.png')
    full_path = os.path.join(png_dir, unique_filename)
    
    plt.savefig(full_path)
    print(f"Image saved to: {full_path}")
    
    plt.close()



def read_time_file(filename):

    with open(filename, 'r') as f:
        lines = f.readlines()
    
    time_data = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            

        parts = re.split(r'\s+', line)
        if len(parts) >= 2:
            metric = parts[0]
            time_str = parts[1]
            

            match = re.match(r'(\d+)m(\d+\.?\d*)s', time_str)
            if match:
                minutes = float(match.group(1))
                seconds = float(match.group(2))
                total_seconds = minutes * 60 + seconds
                
                time_data.append({
                    'metric': metric,
                    'time_string': time_str,
                    'minutes': minutes,
                    'seconds': seconds,
                    'total_seconds': total_seconds
                })
    
    df = pd.DataFrame(time_data)
    return df
