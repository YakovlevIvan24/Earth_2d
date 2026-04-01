import matplotlib.pyplot as plt
import pandas as pd
from collections import defaultdict
import numpy as np
import glob
import os
from typing import Optional,List
import pathlib
import re
import json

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
    print(file_to_write)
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
    specfem_file = f'../topo_Data/rect/rect_A_vx.txt'
    
    rho = 1500
    c = 3000
    magic = c**2 * rho / h**2 * np.pi / 41064586571.27474
    print(f'magic = {magic}')
    scale = 1*10e19
    rect_scale = scale * magic
    specfem_scale = rect_scale 

    df_rect = pd.read_csv(rect_file, sep="\s+")
    receivers = sorted(df_rect.columns[1:], key=lambda x: int(x[1:]))

    df_specfem = pd.read_csv(specfem_file, sep='\s+')
    

    ids = defaultdict(int, {name: i+1 for (i, name) in enumerate(receivers)})
    plt.figure(figsize=(15, 8))
    plt.plot([], [], color='red', linewidth=1, label='rect')
    plt.plot([], [], color='blue', linewidth=1, label='topo')
    receivers.remove('A10')
    for i, name in enumerate(receivers):
        plt.plot(df_rect.iloc[:,0].to_numpy(), rect_scale * df_rect[name].to_numpy() + ids[name], linewidth=1.5, color='red')
        plt.plot(df_specfem.iloc[:,0].to_numpy(), specfem_scale * df_specfem[name].to_numpy() + ids[name], linewidth=1, color='blue')
        
    # plt.title(recevier_set + '_' + v_component + f', h = {h}')
    
    plt.xlabel('Time, s')
    plt.ylabel('Receiver id')
    plt.legend(loc='upper right')
    plt.yticks(list(range(len(receivers) + 1)))
    # plt.xlim([0,1000])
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

def interpolate(time:pd.Series, df_ref:pd.DataFrame):
    
    j=0
    result = pd.DataFrame()
    result['#T'] = time
    result["A5"] =  0.0
    for i in range(len(time)):
        t = time.iloc[i]
        while j < len(df_ref['#T']) - 1 and df_ref.iloc[j,0] < t:
            j+=1
        if j == len(df_ref['#T']) - 1:
            result.iloc[i,1] = df_ref.iloc[-1,1]
            continue
        if j == 0:
            result.iloc[i,1] = df_ref.iloc[0,1]
            continue
        else:
            next_t, prev_t = df_ref.iloc[j,0], df_ref.iloc[j-1,0]
            next_v, prev_v = df_ref.iloc[j,1], df_ref.iloc[j-1,1]
        
        if not np.isclose(next_t, prev_t, atol=1e-8):
            result.iloc[i,1] = prev_v + (t - prev_t) * (next_v - prev_v) / (next_t - prev_t)



    return result


def plot_err(h_arr_rect:List,h_arr_specfem:List,receiver_set, v_component):

    df_rect = pd.DataFrame()
    df_specfem = pd.DataFrame()
    df_err = pd.DataFrame()

    rect_errors = []
    specfem_errors = []
    h_values_plot_rect = []
    h_values_plot_specfem = []



    for h in h_arr_rect:

        rho = 1500
        c = 3000
        magic = c**2 * rho / h**2 * np.pi / 41064586571.27474
        print(f'magic = {magic}')
        scale = 10e13 
        rect_scale = scale * magic
        specfem_scale = scale 



        base_dir = f'data/{h}/'
        with open(base_dir + 'params.json') as f:
            params = json.load(f)
        
        rect_dt = params['t_rect']

        rect_file = base_dir + f'rect/rect_{receiver_set}_{v_component}.txt'


        

        df_ref = pd.read_csv(f'specfem/reference_{receiver_set}_{v_component}.txt', sep="\s+")[['#T', 'A5']] * specfem_scale
        df_rect = pd.read_csv(rect_file, sep="\s+")[['#T', 'A5']] * rect_scale

        print(f"\n rect h={h}")
        print(f"rect_scale = {rect_scale}, specfem_scale = {specfem_scale}")
        print(f"df_ref min/max/mean: {df_ref['A5'].min():.3e} / {df_ref['A5'].max():.3e} / {df_ref['A5'].mean():.3e}")
        print(f"df_rect min/max/mean: {df_rect['A5'].min():.3e} / {df_rect['A5'].max():.3e} / {df_rect['A5'].mean():.3e}")

        # q1 = df_rect['#T'].quantile(0.25)
        # q2 = df_rect['#T'].quantile(0.75)
        # df_rect = df_rect[(df_rect['#T'] > q1) & (df_rect['#T'] < q2)]

        df_ref_to_rect = interpolate(df_rect['#T'], df_ref)
        rect_err = rect_dt * np.linalg.norm( (df_rect['A5'].values - df_ref_to_rect['A5'].values))
        # rect_err = np.sqrt(rect_dt * np.sum((df_rect['A5'].values - df_ref_to_rect['A5'].values)**2))


        rect_errors.append(rect_err)
        h_values_plot_rect.append(h)

    for h in h_arr_specfem:

        rho = 1500
        c = 3000
        magic = c**2 * rho / h**2 * np.pi / 41064586571.27474
        print(f'magic = {magic}')
        scale = 10e13 
        rect_scale = scale * magic
        specfem_scale = scale 


        base_dir = f'data/{h}/'
        with open(base_dir + 'params.json') as f:
            params = json.load(f)
        
        specfem_dt = params['t_specfem']
        specfem_file = base_dir + f'specfem/specfem_{receiver_set}_{v_component}.txt'

        df_ref = pd.read_csv(f'specfem/reference_{receiver_set}_{v_component}.txt', sep="\s+")[['#T', 'A5']] * specfem_scale
        df_specfem = pd.read_csv(specfem_file, sep='\s+')[['#T', 'A5']] * specfem_scale

        print(f"\n specfem h={h}")
        print(f"rect_scale = {rect_scale}, specfem_scale = {specfem_scale}")
        print(f"df_ref min/max/mean: {df_ref['A5'].min():.3e} / {df_ref['A5'].max():.3e} / {df_ref['A5'].mean():.3e}")
        print(f"df_specfem min/max/mean: {df_specfem['A5'].min():.3e} / {df_specfem['A5'].max():.3e} / {df_specfem['A5'].mean():.3e}")

        # q1 = df_specfem['#T'].quantile(0.25)
        # q2 = df_specfem['#T'].quantile(0.75)
        # df_specfem = df_specfem[(df_specfem['#T'] > q1) & (df_specfem['#T'] < q2)]

        
        df_ref_to_specfem = interpolate(df_specfem['#T'], df_ref)
        specfem_err = specfem_dt * np.linalg.norm((df_specfem['A5'].values - df_ref_to_specfem['A5'].values))
        # specfem_err = np.sqrt(specfem_dt * np.sum((df_specfem['A5'].values - df_ref_to_specfem['A5'].values)**2))

        specfem_errors.append(specfem_err)
        h_values_plot_specfem.append(h)
    
    df_err_rect = pd.DataFrame({
        'h_rect': h_values_plot_rect,
        'rect_err': rect_errors,
    })

    df_err_specfem = pd.DataFrame({
        'h_specfem': h_values_plot_specfem,
        'specfem_err': specfem_errors
    })
    


    plt.plot(df_err_rect['h_rect'].values, df_err_rect['rect_err'].values,'b', label='rect')
    plt.plot(df_err_specfem['h_specfem'].values, df_err_specfem['specfem_err'].values,'r', label='specfem')
    plt.ticklabel_format(axis='y', style='sci', scilimits=(0,0))
    plt.xlabel('h, m')
    plt.ylabel('L2 norm')
    # plt.xscale('log')
    # plt.yscale('log')
    plt.title(f'Зависимость ошибки от шага сетки \n {receiver_set}_{v_component}')
    plt.legend()
    plt.grid(True)
    plt.savefig('png/err.png')
    
    
    
    plt.show()



def plot_time(h_arr:List):

    base_rect_file = 'rect_time.txt'
    base_specfem_file = 'specfem_time.txt'
    h_arr = h_arr[:-1]

    specfem_time = []
    rect_time = []

    for h in h_arr:

        base_dir = f'data/{h}/'

        df_rect = read_time_file(base_dir + base_rect_file)
        df_specfem = read_time_file(base_dir + base_specfem_file)
        specfem_time.append(df_specfem.loc[df_specfem['metric'] == 'real', 'total_seconds'].values[0])
        rect_time.append(df_rect.loc[df_rect['metric'] == 'real', 'total_seconds'])

        print(df_rect)
        print(df_specfem)
    
    plt.plot(h_arr,rect_time, 'b', label='rect')
    plt.plot(h_arr,specfem_time,'r', label='specfem')
    plt.legend()
    plt.xticks(h_arr)
    plt.grid(True)
    plt.xlabel('h, m')
    plt.ylabel('real time, s')
    plt.title('График зависимости времени расчета от шага сетки')
    plt.savefig('png/time.png')



def plot_data(h):

    base_dir = f'data/{h}/'
    rect_A_receivers = sorted(glob.glob(base_dir + 'rect/A_vx.txt'))
    # rect_B_receivers = glob.glob(base_dir + 'rect/point_savers/B*.txt')

    # Теперь в data/rect/лежат A_vx.txt и проч.
    for file in rect_A_receivers:    
        proccess_rect(file, 'vx')
        # proccess_rect(file, 'vy')

    proccess_rect('../A_vx_topo_mars.txt', 'vx')
    #todo
    rect_A_receivers_vx = glob.glob(base_dir + 'rect/A_vx.txt')
    rect_A_receivers_vz = glob.glob(base_dir + 'rect/A_vz.txt')
    rect_B_receivers_vx = glob.glob(base_dir + 'rect/B_vx.txt')
    rect_B_receivers_vx = glob.glob(base_dir + 'rect/A_vz.txt')


    specfem_A_receivers_vx = glob.glob(base_dir + 'specfem/specfem_A_vx.txt')
    specfem_A_receivers_vz = glob.glob(base_dir + 'specfem/specfem_A_vz.txt')
    specfem_B_receivers_vx = glob.glob(base_dir + 'specfem/specfem_B_vx.txt')
    specfem_B_receivers_vz = glob.glob(base_dir + 'specfem/specfem_B_vz.txt')

    for file in specfem_A_receivers_vx + specfem_A_receivers_vz:
        proccess_specfem(file, None)

    # for file in specfem_B_receivers_vx + specfem_B_receivers_vz:
    #     proccess_specfem(file, None)

    plot_seismogram(h,'A', 'vx')
    # plot_seismogram(h,'A', 'vy')
