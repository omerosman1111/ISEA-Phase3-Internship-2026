import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(('0.0.0.0', 5000))

print("Server listening on port 5000...")

total_unique = 0
total_duplicates = 0
received_seqs = set()

while True:
    data, addr = sock.recvfrom(1024)
    message = data.decode()

    parts = message.split('|')
    if len(parts) < 2:
        continue

    seq = int(parts[0])
    msg = parts[1]

    if seq in received_seqs:
        total_duplicates += 1
        print("DUPLICATE seq=" + str(seq) + " | " + msg)
    else:
        received_seqs.add(seq)
        total_unique += 1
        print("Received seq=" + str(seq) + " | " + msg)

    ack = "ACK|" + str(seq)
    sock.sendto(ack.encode(), addr)

    if total_unique == 10:
        break

print("")
print("TOTAL_UNIQUE_MESSAGES_RECEIVED=" + str(total_unique))
print("TOTAL_DUPLICATES_DETECTED=" + str(total_duplicates))
print("STATUS=SUCCESS")

sock.close()