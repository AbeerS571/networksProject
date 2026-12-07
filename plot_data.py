import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# 1. Define the columns produced by your Sender (Task 16 has 5 columns)
col_names = ['Sequence', 'SendTime', 'AckTime', 'RTT', 'LossRate']

# 2. Read the file while skipping corrupted lines
try:
    df = pd.read_csv('sender_log.csv', names=col_names, on_bad_lines='skip')
    
    # 3. Clean null bytes: Convert everything to numbers, turn errors into "NaN"
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # 4. Remove the corrupted "NaN" rows
    df = df.dropna()
    
    print(f"Successfully loaded {len(df)} valid packets for plotting.")

except FileNotFoundError:
    print("Error: 'sender_log.csv' not found. Run the sender first!")
    exit()

# --- Now you can plot using the clean 'df' ---

# Task 14: RTT Plot
plt.figure(figsize=(10, 5))
plt.plot(df['Sequence'], df['RTT'] * 1000, marker='o', color='b') # Convert to ms
plt.title('Network Performance: Sequence Number vs. RTT')
plt.xlabel('Sequence Number')
plt.ylabel('RTT (Milliseconds)')
plt.grid(True)
plt.savefig('rtt_analysis.png')
plt.show()

# Task 14: Histogram
plt.figure(figsize=(10, 6))
plt.hist(df['RTT'] * 1000, bins=15, color='forestgreen', edgecolor='black')
plt.title('Task 14: RTT Distribution')
plt.xlabel('RTT (ms)')
plt.ylabel('Frequency')
plt.savefig('rtt_histogram.png')
plt.show()