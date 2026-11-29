import socket
import time

SERVER_IP = '10.0.0.1'
SERVER_PORT = 5000
TOTAL_MSGS = 10

def send_messages(mode, msg_size):
    data_payload = 'A' * msg_size
    response_times = []
    total_bytes = 0

    print("\n--- Mode: " + mode + " | Size: " + str(msg_size) + " bytes ---")

    if mode == "persistent":
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((SERVER_IP, SERVER_PORT))

        for i in range(1, TOTAL_MSGS + 1):
            message = str(i) + "|" + str(msg_size) + "|" + data_payload
            t_start = time.time()
            sock.sendall(message.encode())
            reply = sock.recv(4096)
            t_end = time.time()
            rt = round(t_end - t_start, 6)
            response_times.append(rt)
            total_bytes += msg_size
            print("MSG " + str(i) + " | reply: " + reply.decode() + " | time: " + str(rt) + "s")

        sock.close()

    elif mode == "new_connection":
        for i in range(1, TOTAL_MSGS + 1):
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            t_start = time.time()
            sock.connect((SERVER_IP, SERVER_PORT))
            message = str(i) + "|" + str(msg_size) + "|" + data_payload
            sock.sendall(message.encode())
            reply = sock.recv(4096)
            t_end = time.time()
            sock.close()
            rt = round(t_end - t_start, 6)
            response_times.append(rt)
            total_bytes += msg_size
            print("MSG " + str(i) + " | reply: " + reply.decode() + " | time: " + str(rt) + "s")

    avg_rt = round(sum(response_times) / len(response_times), 6)
    total_time = round(sum(response_times), 6)
    throughput = round(total_bytes / total_time, 2) if total_time > 0 else 0

    print("AVG_RESPONSE_TIME=" + str(avg_rt))
    print("THROUGHPUT_BYTES_PER_SEC=" + str(throughput))
    print("STATUS=SUCCESS")

    return avg_rt, throughput, response_times

# --- Run all 6 combinations ---
results = []
all_logs = []

for mode in ["persistent", "new_connection"]:
    for size in [128, 512, 1024]:
        avg_rt, throughput, rtimes = send_messages(mode, size)
        results.append((mode, size, avg_rt, throughput))
        for i, rt in enumerate(rtimes, 1):
            all_logs.append((mode, size, i, rt))

# --- Print result table ---
print("\n\n=== RESULT TABLE ===")
print("mode,message_size_bytes,average_response_time_seconds,throughput_bytes_per_second,status")
for mode, size, avg_rt, throughput in results:
    print(mode + "," + str(size) + "," + str(avg_rt) + "," + str(throughput) + ",SUCCESS")

# --- Print message log ---
print("\n=== MESSAGE LOG (60 rows) ===")
print("mode,message_size_bytes,message_number,response_time_seconds")
for mode, size, num, rt in all_logs:
    print(mode + "," + str(size) + "," + str(num) + "," + str(rt))