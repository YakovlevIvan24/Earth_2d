#!/usr/bin/env python3
"""
Combine SPECFEM2D seismogram files into single files per receiver set
Takes files like AA.S0001.BXX.semd and creates specfem_A_vx.txt with all A receivers
"""
import glob
import os
import sys
import pandas as pd
import numpy as np

def combine_receivers(pattern, output_name, time_shift=0.0):
    """
    Combine SEMD files matching pattern into a single output file
    
    Args:
        pattern: glob pattern for SEMD files (e.g., '../OUTPUT_FILES/AA.S*.BXX.semd')
        output_name: name of output file (e.g., 'specfem_A_vx.txt')
        time_shift: time shift to apply to all times (default: 0.0)
    """
    files = sorted(glob.glob(pattern))
    
    if not files:
        print(f"Warning: No files found for pattern {pattern}")
        return
    
    print(f"Combining {len(files)} files → {output_name}")
    
    # Extract receiver numbers
    receiver_nums = []
    for f in files:
        basename = os.path.basename(f)
        # Format: AA.S0001.BXX.semd or AA.S0001.BXZ.semd
        num_str = basename.split('AA.S')[1].split('.')[0]  # '0001'
        num_int = int(num_str)  # Remove leading zeros: 1
        receiver_nums.append(num_int)
    
    # Read all files
    times = None
    all_data = {}
    
    for f, num in zip(files, receiver_nums):
        data = np.loadtxt(f)
        times_raw = data[:, 0]
        values = data[:, 1]
        
        if times is None:
            times = times_raw + time_shift
        
        all_data[f'A{num}'] = values
    
    # Create dataframe
    df_dict = {'#T': times}
    df_dict.update(all_data)
    
    # Sort columns by receiver number
    columns = ['#T'] + sorted([k for k in all_data.keys()], key=lambda x: int(x[1:]))
    df = pd.DataFrame(df_dict)[columns]
    
    # Save
    df.to_csv(output_name, sep=' ', index=False, float_format='%.6e')
    print(f"  Saved {len(df)} timesteps with {len(columns)-1} receivers")

# Change to DATA directory
os.chdir('/home/user/new_rect/earth/semispace_to_circle/specfem/DATA')

# Calculate time shift
first_semd = '../OUTPUT_FILES/AA.S0001.BXX.semd'
if os.path.exists(first_semd):
    first_line = np.loadtxt(first_semd, max_rows=1)
    time_shift = -1 * first_line[0]
    print(f"Time shift: {time_shift}")
else:
    time_shift = 0.0
    print("Warning: First SEMD file not found, using zero time shift")

# Combine A receivers
combine_receivers('../OUTPUT_FILES/AA.S*.BXX.semd', 'specfem_A_vx.txt', time_shift)
combine_receivers('../OUTPUT_FILES/AA.S*.BXZ.semd', 'specfem_A_vz.txt', time_shift)

print("Done!")
