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



def proccess_rect(h, component = 'vx'):

    out_file_name = f"data/topo/{h}/rect/A_{component}.txt"
    in_file_name = f"data/topo/{h}/rect/gnuplot/A_{component}*.txt"
    
    data = []
    with open("params.json") as f:
        params = json.load(f)

    dt = params["t_rect"]
    files = glob.glob(in_file_name)
    for fpath in sorted(files):

        fname = os.path.basename(fpath).replace(".txt", "")
        t = int(fname[-6:])

        with open(fpath) as f:
            vals = [t*dt] + [line.strip() for line in f]

        data.append(vals)


    receiver = os.path.basename(in_file_name).replace('.txt', '')
    df_read = pd.DataFrame(data)
    columns_len = df_read.shape[1]
    columns_names = ['#T']
    dir = pathlib.Path(in_file_name).parent.parent
    if receiver.startswith('A'):
        file_to_write = str(dir) + f'/rect_A_{component}.txt'
        columns_names += [f'A{i}' for i in reversed(range(1,columns_len))]
    else:
        file_to_write = str(dir) + f'/rect_B_{component}.txt'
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

    rect_file = f'data/topo/{h}/rect/rect_{recevier_set}_{v_component}.txt'
    topo_file = f'rect/rect_topo_A_vx.txt'
    

    df_rect = pd.read_csv(rect_file, sep="\s+")
    receivers = sorted(df_rect.columns[1:], key=lambda x: int(x[1:]))

    df_topo = pd.read_csv(topo_file, sep='\s+')
    

    ids = defaultdict(int, {name: i+1 for (i, name) in enumerate(receivers)})
    plt.figure(figsize=(15, 8))
    plt.plot([], [], color='red', linewidth=1, label='flat')
    plt.plot([], [], color='blue', linewidth=1, label='topo')
    receivers.remove('A10')
    scale = 1e10
    for i, name in enumerate(receivers):
        plt.plot(df_rect.iloc[:,0].to_numpy(), scale * df_rect[name].to_numpy() + ids[name], linewidth=1.5, color='red')
        plt.plot(df_topo.iloc[:,0].to_numpy(), scale * df_topo[name].to_numpy() + ids[name], linewidth=1, color='blue')
        

    plt.xlabel('Time, s')
    plt.ylabel('Receiver id')
    plt.legend(loc='upper right')
    plt.yticks(list(range(len(receivers) + 1)))
    # plt.xlim([0,1000])
    png_dir = 'png/topo/'
    os.makedirs(png_dir, exist_ok=True)
    
    unique_filename = get_unique_filename(png_dir, f'{h}/' + recevier_set + '_' + v_component + '.png')
    full_path = os.path.join(png_dir, unique_filename)
    
    plt.savefig(full_path)
    print(f"Image saved to: {full_path}")
    
    plt.close()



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


def plot_data(h):

    base_dir = f'data/topo/{h}/'
    # rect_A_receivers = sorted(glob.glob(base_dir + 'rect/A_vx.txt'))

    # Собрать данные с ресиверов
    proccess_rect(h, 'vx')
    # proccess_rect(file, 'vy')

    #todo
    rect_A_receivers_vx = glob.glob(base_dir + 'rect/A_vx.txt')
    rect_A_receivers_vz = glob.glob(base_dir + 'rect/A_vz.txt')
    rect_B_receivers_vx = glob.glob(base_dir + 'rect/B_vx.txt')
    rect_B_receivers_vx = glob.glob(base_dir + 'rect/A_vz.txt')

    plot_seismogram(h,'A', 'vx')
    # plot_seismogram(h,'A', 'vy')