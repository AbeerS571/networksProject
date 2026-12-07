import socket
import struct
import time
import csv
import sqlite3
import pandas as pd
from database_manager import save_to_db, analyze_correlation

class NetworkPredictor:
    def __init__(self):
        # Define the Heuristic Table as a internal dictionary for the "AI"
        self.max_sleep_ratio = 0.5
        self.loss_delay = 2.0  # 2000ms
        self.rtt_delay = 1.2   # 1200ms
        self.normal_delay = 0.8 # 800ms

    def predict_delay(self, rtt, loss):
        """
        Task 21: Predicts the required timeout delay based on 
        the current RTT and Loss Rate.
        """
        # Logic to determine which "entry" in the table to use
        if loss > 0.15:
            timeout, wait= self.loss_delay, 0.5
        
        # If RTT > 550ms (0.55s), return a 1200ms delay
        elif rtt > 0.55:
            timeout, wait= self.rtt_delay, 0.2
        else:
            timeout, wait = self.normal_delay, 0.0
        
        max_allowed_wait =  self.rtt_delay * self.max_sleep_ratio
        if wait > max_allowed_wait:
            wait = max_allowed_wait
        
        # Default case
        return timeout, wait
            
        # Return the predicted number of seconds to delay (the timeout)
        # return self.heuristic_table[state]



predictor = NetworkPredictor()
attempt = 0
success = 0
loss = 0.0
#For chaotic
UDP_IP = "127.0.0.1"
Listen_PORT = 5004 # We send to the Proxy, not the Receiver
Destination_port = 5005
PACKET_COUNT = 100
MESSAGE = b"Chaotic packets"

# make socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("127.0.0.1", 5004))
# make header
header = struct.pack('!IId', 1, 0, time.time())

#header and info
packet = header + MESSAGE

def init_db():
    conn = sqlite3.connect('network_stats.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS network_stats 
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                      seq INTEGER, rtt REAL, loss_rate REAL, delay REAL)''')
    conn.commit()
    conn.close()

def log_to_db(seq, rtt, loss, delay):
    conn = sqlite3.connect('network_stats.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO network_stats (seq, rtt, loss_rate, delay) VALUES (?, ?, ?, ?)", 
                   (seq, rtt, loss, delay))
    conn.commit()
    conn.close()

def ai_analyze_and_intervene(sock):
    conn = sqlite3.connect('network_stats.db')
    df = pd.read_sql_query("SELECT rtt, loss_rate FROM network_stats", conn)
    conn.close()
    
    if len(df) > 5:
        # Calculate correlation between RTT spikes and Loss
        correlation = df['rtt'].corr(df['loss_rate'])
        print(f"\n[AI Analysis] RTT/Loss Correlation: {correlation:.2f}")
        
        # INTERVENTION: If correlation is high (>0.5), the AI assumes congestion
        if correlation > 0.5:
            print("[!] AI INTERVENTION: High Congestion Detected. Increasing timeout to 1.5s.")
            sock.settimeout(1.5)
        else:
            print("[#] AI Status: Network stable. Maintaining 0.8s timeout.")
            sock.settimeout(0.8)
def get_intervention_strategy(rtt, loss_rate):
    """
    Task 20: Heuristic Table Logic
    Determines the state of the network and the required intervention.
    """
    if rtt < 0.2 and loss_rate < 0.05:
        return "FINE", 0.8
    elif 0.2 <= rtt <= 0.6 or 0.05 <= loss_rate <= 0.15:
        return "SLOWING DOWN", 1.2
    else:
        return "BAD", 2.0

def get_heuristic_category(rtt, loss_rate):
    """
    Task 20: Heuristic Table
    Decides the network state and the intervention level.
    """
    # Category 1: Fine
    if rtt < 0.15 and loss_rate < 0.05:
        return "FINE", 0.8
    
    # Category 2: SLOWING DOWN
    elif rtt < 0.55 and loss_rate < 0.10:
        return "SLOWING DOWN", 1.2
    
    # Category 3: BAD
    else:
        return "BAD", 2.0


init_db()
sock.settimeout(0.8)
attempt, success = 0,0
print(f"Sender started. Targeting Proxy on {Listen_PORT}...")

with open('sender_log.csv', 'w', newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(['Sequence', 'SendTime', 'AckTime', 'RTT', 'LossRate'])
    for i in range(1, PACKET_COUNT + 1):
       
        sent_time = time.time()
        header = struct.pack("!IId", i, 0, sent_time)
        print(f"[Binary Header] {header.hex(':')}")
        conn = sqlite3.connect('network_stats.db')
        df = pd.read_sql_query("SELECT rtt, loss_rate FROM network_stats ORDER BY id DESC LIMIT 1", conn)
        conn.close()
        if not df.empty:
            last_rtt = df['rtt'].iloc[0]
            last_loss = df['loss_rate'].iloc[0]
            
            # Call the Python prediction program
            predicted_timeout, wait_time = predictor.predict_delay(last_rtt, last_loss)
            
            # Apply adjustment BEFORE sending
            
            print(f"\n[AI Pre-Check] Seq {i}: Predicted Timeout {predicted_timeout}s")
        else:
            # Default for the very first packet
            predicted_timeout = 0.8
            wait_time = 0.1

        

        if wait_time > 1.0:
            print(f"[Guardrail] Warning: AI requested {wait_time}s sleep. Capping at 1.0s.")
            wait_time = 1.0

        # Apply the sleep
        if wait_time > 0:
            print(f"[AI Control] Safe Pause: {wait_time}s")
            time.sleep(wait_time)

        #Final check: Ensure timeout is always significantly larger than the sleep
        if predicted_timeout <= wait_time:
            predicted_timeout = wait_time + 0.5  # Ensure a 500ms buffer
       
        payload = b"Packet Payload"
        packet = header + payload
        sock.settimeout(predicted_timeout)
        acked = False
        retransmissions = 0

        while not acked:
            attempt += 1
            send_time = time.time()
            sock.sendto(packet, (UDP_IP, Destination_port))
            if retransmissions == 0:
                    print(f"Sending Seq {i}...", end=" ")
            else:
                print(f"Retransmitting Seq {i} (Attempt {retransmissions})...", end=" ")
            

            try:
                ack_data, addr = sock.recvfrom(1024)
                ack_time = time.time()
                if len(ack_data) == 4:
                    received_ack_seq = struct.unpack("!I", ack_data)[0]
                    

                    if i % 5 == 0:
                        ai_analyze_and_intervene(sock)

                    if received_ack_seq == i:
                        print(f"Confirmed ACK {i}")
                        
                        success +=1
                        rtt = ack_time - send_time
                        loss = (attempt - success)/attempt

                      
                        state, new_timeout = get_intervention_strategy(rtt, loss)
                        category, recommended_timeout = get_heuristic_category(rtt, loss)
                        baseline_rtt = None

                    
                        if baseline_rtt is None:
                            baseline_rtt = rtt
                        estimated_delay = max(0, rtt - baseline_rtt)
                        log_to_db(i, rtt, loss, baseline_rtt)
                        save_to_db(i, rtt, loss, baseline_rtt)
                        print(f"Confirmed ACK {i} | RTT: {rtt:.4f}s")
                        acked = True

                  

                        if i % 5 == 0:  # Every 5 packets, check for patterns
                            category, recommended_timeout = get_heuristic_category(rtt, loss)
                            corr_score = analyze_correlation()
                            
                            print(f"\n--- AI Assessment (Seq {i}) ---")
                            print(f"Correlation: {corr_score:.2f} | Category: {category}")
                            print(f"Predicted Delay Strategy: {predicted_timeout}s")
    
                            sock.settimeout(predicted_timeout)
                            # Apply the intervention determined by the Heuristic Table
                            
                            print(f"Action: Timeout set to {predicted_timeout}s")
                        writer.writerow([i, send_time, ack_time, rtt,loss])
                        print(f"Rolling Packet Loss: {loss:.2%} ({attempt - success} drops)")
                else:
                    print(f"Ignored weird packet of size {len(ack_data)}")

            
                
                
            except socket.timeout:
                # This triggers if the Chaos Proxy drops the packet or the ACK
                print("\n[!] Timeout occurred. No ACK received.")
                print(f"Timeout! Current Loss Rate: {((attempt - success) / attempt):.2%}")
                retransmissions += 1
                if retransmissions > 5:
                    print("Max retransmissions reached. Moving to next packet.")
                    break

    time.sleep(0.1) # Small rest between packets

def calculate_goodput(csv_file, payload_size_bytes):
    df = pd.read_csv(csv_file)
    
    # Total successful unique packets (Successes)
    successful_packets = df['Sequence'].nunique()
    total_data_bits = successful_packets * payload_size_bytes * 8
    
    # Total time from first send to last ACK
    start_time = df['SendTime'].min()
    end_time = df['AckTime'].max()
    total_duration = end_time - start_time
    
    goodput_bps = total_data_bits / total_duration
    
    print(f"--- Goodput Analysis ---")
    print(f"Total Successful Packets: {successful_packets}")
    print(f"Total Time: {total_duration:.2f} seconds")
    print(f"Goodput: {goodput_bps:.2f} bps (bits per second)")
    return goodput_bps
calculate_goodput('sender_log.csv', 14)

print("Transfer complete.")