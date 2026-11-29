import socket
import time

SERVER_IP = '10.0.0.1'
SERVER_PORT = 5000
TIMEOUT = 0.5
TOTAL_MSGS = 10

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(TIMEOUT)

total_packets_sent = 0
total_retransmissions = 0
start_time = time.time()

for seq in range(1, TOTAL_MSGS + 1):
    message = str(seq) + "|Message " + str(seq) + " from h2"
    acked = False

    while not acked:
        sock.sendto(message.encode(), (SERVER_IP, SERVER_PORT))
        total_packets_sent += 1
        print("Sent seq=" + str(seq))

        try:
            data, _ = sock.recvfrom(1024)
            response = data.decode()
            parts = response.split('|')

            if parts[0] == 'ACK' and int(parts[1]) == seq:
                print("ACK received for seq=" + str(seq))
                acked = True
            else:
                print("Wrong ACK, retransmitting seq=" + str(seq))
                total_retransmissions += 1

        except socket.timeout:
            print("Timeout! Retransmitting seq=" + str(seq))
            total_retransmissions += 1

transfer_time = round(time.time() - start_time, 4)

print("")
print("TOTAL_MESSAGES=10")
print("LOSS_PERCENT=0")
print("TIMEOUT=0.5")
print("TOTAL_PACKETS_SENT=" + str(total_packets_sent))
print("TOTAL_RETRANSMISSIONS=" + str(total_retransmissions))
print("TRANSFER_TIME_SECONDS=" + str(transfer_time))
print("STATUS=SUCCESS")

sock.close()