import sqlite3
import pandas as pd

def save_to_db(sequence, rtt, loss, delay):
    conn = sqlite3.connect('network_stats.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS stats 
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                      sequence INTEGER, rtt REAL, loss REAL, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    cursor.execute("INSERT INTO stats (sequence, rtt, loss) VALUES (?, ?, ?)", (sequence, rtt, loss))
    conn.commit()
    conn.close()

def analyze_correlation():
    conn = sqlite3.connect('network_stats.db')
    df = pd.read_sql_query("SELECT rtt, loss_rate FROM network_stats", conn)
    conn.close()
    
    # Check if we have enough data and if there is actually any variation
    if len(df) > 10:
        # If all loss_rates are 0, std() is 0, which causes the NaN error
        if df['loss_rate'].std() == 0 or df['rtt'].std() == 0:
            return 0.0 # No variation means no correlation yet
            
        correlation = df['rtt'].corr(df['loss_rate'])
        return correlation if not pd.isna(correlation) else 0.0
    return 0.0