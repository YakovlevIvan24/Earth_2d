import pandas as pd
import numpy as np
import glob
import os




def read_and_dump(file_to_read, col=None):

    receiver = os.path.basename(file_to_read).replace('.txt', '')
    df_read = pd.read_csv(file_to_read, sep='\s+')

    if receiver.startswith('A'):
        file_to_write = f'rect_A_{col}.txt'
    else:
        file_to_write = f'rect_B_{col}.txt'


    if not os.path.exists(file_to_write):
        df_write = pd.DataFrame()
        df_write['#T'] = df_read['#T']
        
    else:
        df_write = pd.read_csv(file_to_write, sep='\s+')

    df_write[receiver] = df_read[col]
    df_write.to_csv(file_to_write, sep=' ', index=False, float_format="%.6e")
    print(df_read)



files_to_read = sorted(glob.glob('result/point_savers/A*.txt') + glob.glob('result/point_savers/B*.txt'))
print(files_to_read)

files_x = ['rect_A_vx.txt', 'rect_B_vx.txt']
files_y = ['rect_A_vy.txt', 'rect_B_vy.txt']


for file in files_x:
    if os.path.exists(file):
        os.remove(file)

for file in files_y:
    if os.path.exists(file):
        os.remove(file)

for file_to_read in files_to_read:    
    read_and_dump(file_to_read, 'vx')
    read_and_dump(file_to_read, 'vy')

# for file_to_read in zip(files_to_read, files_y):    
    # read_and_dump(file_to_read, file_to_write, 'vy')


