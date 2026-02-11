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

    data = pd.read_csv(file, sep='\s+')
    
    
    if 'vx' in file:
        value = 'vx'
    elif 'vz' in file:
        value = 'vy'
    else:
        value = file[-6:-4]
        if value == 'vz':
            value = 'vy'
    
    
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
    df_read = pd.read_csv(file_to_read, sep='\s+', header=None)
    columns_len = df_read.shape[1]
    columns_names = ['#T']
    dir = pathlib.Path(file_to_read).parent
    if receiver.startswith('A'):
        file_to_write = str(dir) + f'/rect_A_{col}.txt'
        columns_names += [f'A{i}' for i in reversed(range(1,columns_len))]
    else:
        file_to_write = str(dir) + f'/rect_B_{col}.txt'
        columns_names += [f'B{i}' for i in reversed(range(1,columns_len))]

    df_read.columns = columns_names

    df_read.to_csv(file_to_write, sep=' ', index=False, float_format="%.6e")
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


def plot_seismogram(h,recevier_set, v_component):

    rect_file = f'data/{h}/rect/rect_{recevier_set}_{v_component}.txt'
    specfem_file = f'data/{h}/specfem/specfem_{recevier_set}_{v_component}.txt'
    
    rho = 1500
    c = 3000
    magic = c**2 * rho / h**2 * np.pi / 41064586571.27474
    print(f'magic = {magic}')
    scale = 10e13 
    rect_scale = scale * magic
    specfem_scale = scale 

    df_rect = pd.read_csv(rect_file, sep="\s+")
    receivers = sorted(df_rect.columns[1:], key=lambda x: int(x[1:]))

    df_specfem = pd.read_csv(specfem_file, sep='\s+')
    

    ids = defaultdict(int, {name: i+1 for (i, name) in enumerate(receivers)})
    plt.figure(figsize=(15, 8))
    plt.plot([], [], color='red', linewidth=1, label='rect')
    plt.plot([], [], color='blue', linewidth=1, label='specfem')
    plt.plot([], [], color='green', linewidth=1, label='fortran')
    plt.plot([], [], color='black', linewidth=1, label='err')
    
    for i, name in enumerate(receivers):
        plt.plot(df_rect.iloc[:,0].to_numpy(), rect_scale * df_rect[name].to_numpy() + ids[name], linewidth=1, color='red')
        plt.plot(df_specfem.iloc[:,0].to_numpy(), specfem_scale * df_specfem[name].to_numpy() + ids[name], linewidth=1, color='blue')
        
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
