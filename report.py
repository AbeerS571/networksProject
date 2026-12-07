import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Fetch data from the systematic database you created
conn = sqlite3.connect('network_stats.db')
df = pd.read_sql_query("SELECT * FROM network_stats", conn)
conn.close()

# 2. Calculate Correlation
correlation = df['rtt'].corr(df['loss_rate'])

# 3. Create a Visualization for the Report
plt.figure(figsize=(10, 6))
sns.regplot(x='rtt', y='loss_rate', data=df, scatter_kws={'s':50}, line_kws={'color':'red'})

plt.title(f'Task 19: RTT vs. Packet Loss Correlation\n(Pattern Match Score: {correlation:.4f})')
plt.xlabel('RTT (Seconds)')
plt.ylabel('Rolling Loss Rate')
plt.grid(True)

# 4. Save the evidence
plt.savefig('task19_ai_evidence.png')
print(f"Analysis Complete.")
print(f"Pattern Detected: {correlation:.4f}")
if correlation > 0.5:
    print("Conclusion: High Correlation confirmed. AI Intervention was justified.")
else:
    print("Conclusion: Low Correlation. Network is healthy/random.")
plt.show()