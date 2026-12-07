import socket
import random
import time

# Configuration
LISTEN_PORT = 5005
DEST_PORT = 5006
LOSS_CHANCE = 0.3
DELAY_CHANCE = 0.2 
DELAY_TIME = random.uniform(0.1, 0.9)   # Delay in seconds

proxy_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
proxy_sock.bind(("127.0.0.1", LISTEN_PORT))

print(f"Chaos Proxy active. Simulating {LOSS_CHANCE*100}% Loss...")

while True:
    data, addr = proxy_sock.recvfrom(1024)
    
    # 1. SIMULATE PACKET LOSS
    if random.random() < LOSS_CHANCE:
        print(f"--- [DROPPED] Packet from {addr} tossed in the trash!")
        continue  # Skip the rest of the loop; packet is 'lost'

    # 2. SIMULATE DELAY (Congestion)
    if random.random() < DELAY_CHANCE:
        actual_delay = random.uniform(0.1, 0.8)
        print(f"--- [DELAY] Holding packet for {actual_delay}s...")
        time.sleep(actual_delay)

    # 3. FORWARD PACKET
    proxy_sock.sendto(data, ("127.0.0.1", DEST_PORT))
    print(f"Forwarded packet to {DEST_PORT}")