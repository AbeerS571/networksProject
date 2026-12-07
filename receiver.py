import socket
import struct
import time
import csv




def read_header(raw_data): #for reading header
    header_bytes = raw_data[:16] #get first 16

    # int int float
    seq, ack, time = struct.unpack('!IId', header_bytes)
    return seq, ack, time



UDP_IP = "127.0.0.1"
Listen_PORT = 5006
Destination_port = 5004;

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) #make the socket
sock.bind((UDP_IP, Listen_PORT)) #bind them

sequenceNum = 0


# --- Setup CSV File ---
csv_file = open('receiver_log.csv', mode='w', newline='')
csv_writer = csv.writer(csv_file)
# Write the Header row
csv_writer.writerow(['Sequence', 'SentTimestamp', 'ArrivalTimestamp', 'RTT'])



print(f"Listening for packets on {Listen_PORT}...")

#loops to get packets
try:
    while True:

        # checking if data is bad

        data, addr = sock.recvfrom(1024)
    
        # Check the size of the incoming data
        packet_size = len(data)

        packet_size = len(data)
        if packet_size >= 16:
            seq, ack, ts = read_header(data)
            ack_packet = struct.pack("!I", seq)
            arrival_time = time.time()
            print(f"Header Received -> Seq: {seq}")
            # if addr[1] == 5006: # If it's coming FROM the Receiver
            #     sock.sendto(data, ("127.0.0.1", Destination_port)) # Send back to Sender
            # else: # If it's coming FROM the Sender
            #     sock.sendto(data, ("127.0.0.1", Destination_port)) # Send to Receiver
            sock.sendto(ack_packet, ("127.0.0.1", 5004)) 
            print(f"ACK {seq} sent directly to Sender on 5004")

            # print(f"Sent ACK {seq}")
            # print(f"Header Received -> Seq: {seq}, Ack: {ack}, Time: {ts}")

            #unpack again for the file
            seq, ack, sent_time = struct.unpack('!IId', data[:16])
            #calculating rtt
            rtt = arrival_time - sent_time
            #put in the file
            csv_writer.writerow([seq, sent_time, arrival_time, rtt])
            csv_file.flush() # Forces the data to save to the disk immediately

            #checking for packet gaps
            if sequenceNum != 0:
                if seq == sequenceNum +1:
                    print(f"Received packet number: {seq}")
                elif seq > sequenceNum + 1:
                    gap = seq - sequenceNum -1
                    print(f"Missing {gap} packets between {sequenceNum} and {seq}")
                else:
                    print("Out of order or duplicates sent")
            sequenceNum = seq
        elif packet_size == 4:
                ack_packet = struct.pack("!I", seq)

                sock.sendto(ack_packet, ("127.0.0.1", 5004)) 
    
                print(f"ACK {seq} sent directly to Sender on 5004")

        else:
            print(f"Ignoring unknown packet size: {packet_size} bytes")


except KeyboardInterrupt:
    print("Closing log file...")
    csv_file.close()



