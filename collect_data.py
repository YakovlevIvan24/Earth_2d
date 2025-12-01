import pandas as pd
import numpy as np
import glob
import os




def read_and_dump(file_to_read, file_to_write, col=None):

    receiver = os.path.basename(file_to_read).replace('.txt', '')
    df_read = pd.read_csv(file_to_read, sep='\s+')


    if not os.path.exists(file_to_write):
        df_write = pd.DataFrame()
        df_write['#T'] = df_read['#T']
        
    else:
        df_write = pd.read_csv(file_to_write, sep='\s+')

    df_write[receiver] = df_read[col]
    df_write.to_csv(file_to_write, sep=' ', index=False, float_format="%.6e")
    print(df_read)




files_to_read = list(glob.glob('result/point_savers/A*.txt'))
print(files_to_read)

files_x = ['rect_A_vx.txt', 'rect_B_vx.txt']
files_y = ['rect_A_vy.txt', 'rect_B_vy.txt']


for file in files_x:
    if os.path.exists(file):
        os.remove(file)

for file in files_y:
    if os.path.exists(file):
        os.remove(file)

for file_to_read, file_to_write in zip(files_to_read, files_x):    
    read_and_dump(file_to_read, file_to_write, 'vx')

for file_to_read, file_to_write in zip(files_to_read, files_y):    
    read_and_dump(file_to_read, file_to_write, 'vy')


