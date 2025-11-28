import matplotlib.pyplot as plt
import pandas as pd
import numpy as np



def compute_derivative(file):

    colomns_names = ['t', 'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9','A10']
    df = pd.read_csv(file, sep='\s+', names=colomns_names)

    df = df.drop(columns=['A1'])

    old = ['A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9','A10']
    new = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8','A9']
    df = df.rename(columns=dict(zip(old, new)))
    # print(df)

    dt = 0.002
    cols = new  

    for col in cols:
        d = np.array(df[col])
        g = np.copy(d)
        g[1:-1] = -d[0:-2] + d[2:]
        g *= 1.0 / 2 / dt
        df[f'{col}_deriv'] = g


    output_file =  file[:-4] + '_derivative.txt'
    deriv_cols = ['t'] + [f'{col}_deriv' for col in cols]
    df[deriv_cols].to_csv(output_file, sep='\t', index=False, header=False, float_format='%.6e')

    print(f"Derivatives saved to {output_file}")


files = ['receivers_vx.txt', 'receivers_vy.txt', 'receivers_vx_rad.txt', 'receivers_vy_rad.txt']


for file in files:
    compute_derivative(file)