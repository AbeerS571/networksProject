Created a python program that uses a simple AI brain to monitor network traffic and apply breaks in
the transmission speeds if it senses packet loss. The python program will monitor the traffic in the
wireshark socket, if it senses that packet loss is occurring then it will change the speed to minimize
packet loss. The program will also keep track of previous patterns in traffic and adjustments made so
that over time it will become more efficient at predicting when it will need to make a delay and
calculating the delay.
