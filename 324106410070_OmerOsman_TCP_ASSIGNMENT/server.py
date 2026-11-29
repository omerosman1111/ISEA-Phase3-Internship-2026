import socket
import datetime

LOG_FILE = "server_log.txt"
PORT = 5000

log = open(LOG_FILE, "w")
log.write("timestamp,client_ip,mode,msg_id,received_size,ack_sent\n")

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('0.0.0.0', PORT))
server.listen(100)
print("Server listening on port 5000...")

while True:
    conn, addr = server.accept()
    client_ip = addr[0]

    while True:
        try:
            data = conn.recv(4096)
            if not data:
                break

            message = data.decode()
            parts = message.split('|', 2)
            if len(parts) < 3:
                break

            msg_id = parts[0]
            msg_size = parts[1]
            mode = "persistent"

            ack = "ACK|" + msg_id + "|" + msg_size
            conn.sendall(ack.encode())

            ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
            log.write(ts + "," + client_ip + "," + mode + "," + msg_id + "," + msg_size + "," + ack + "\n")
            log.flush()
            print("Received msg_id=" + msg_id + " size=" + msg_size + " from " + client_ip)

        except:
            break

    conn.close()