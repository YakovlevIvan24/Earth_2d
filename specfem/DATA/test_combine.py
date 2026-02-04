import sys
import os

# Test reading
time_file = 'time_col.tmp'
times = []
with open(time_file, 'r') as f:
    for line in f:
        times.append(line.strip())

print(f"Read {len(times)} time entries")
print(f"First 3 times: {times[:3]}")

# Check amp files
for i in range(1, 3):
    amp_file = f'amp_{i}.tmp'
    if os.path.exists(amp_file):
        with open(amp_file, 'r') as f:
            amps = [line.strip() for line in f]
        print(f"File {amp_file}: {len(amps)} entries, first 3: {amps[:3]}")
    else:
        print(f"File {amp_file} NOT FOUND")
