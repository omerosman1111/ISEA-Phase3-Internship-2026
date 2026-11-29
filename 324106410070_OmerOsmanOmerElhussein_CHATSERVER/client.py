import socket
import sys
import time
import threading

SERVER_IP   = '10.0.0.1'
SERVER_PORT = 5000


def receiver_thread(sock, received_times, stop_event, expected_prefix=None):
    """Continuously read broadcast messages from the server."""
    buffer = ""
    while not stop_event.is_set():
        try:
            sock.settimeout(0.5)
            data = sock.recv(4096)
            if not data:
                break
            buffer += data.decode()
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if line.strip() == "":
                    continue
                print("Received:")
                print(line)
                if expected_prefix is not None and expected_prefix in line:
                    received_times.append(time.time())
        except socket.timeout:
            continue
        except:
            break


def interactive_mode():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((SERVER_IP, SERVER_PORT))

    prompt = sock.recv(1024).decode()
    print(prompt, end="")
    username = input().strip()
    sock.sendall(username.encode())

    stop_event = threading.Event()
    t = threading.Thread(target=receiver_thread, args=(sock, [], stop_event), daemon=True)
    t.start()

    print("\nYou are now chatting as", username, "- type messages, Ctrl+C to quit.\n")
    try:
        while True:
            msg = input("Client message: ")
            sock.sendall(msg.encode())
    except KeyboardInterrupt:
        pass
    finally:
        stop_event.set()
        sock.close()


def auto_mode(username, num_messages):
    """
    Used for Task 3 performance measurement.
    Sends num_messages messages back-to-back, and measures the time
    between sending each message and seeing its broadcast echoed back.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((SERVER_IP, SERVER_PORT))

    prompt = sock.recv(1024)  # "Enter Username: "
    sock.sendall(username.encode())

    received_times = []
    stop_event = threading.Event()
    t = threading.Thread(target=receiver_thread,
                         args=(sock, received_times, stop_event, f"[{username}]"),
                         daemon=True)
    t.start()

    sent_times = []
    start_time = time.time()

    for i in range(1, num_messages + 1):
        msg = f"Message {i} from {username}"
        sent_times.append(time.time())
        sock.sendall(msg.encode())
        time.sleep(0.05)   # small pacing delay so messages don't merge in the TCP buffer

    # wait briefly for all broadcasts to arrive back
    time.sleep(1.5)
    stop_event.set()
    end_time = time.time()
    sock.close()

    delivered = len(received_times)
    total_time = end_time - start_time

    # Compute average delivery delay (matching sent[i] with received[i] in order)
    delays = []
    for i in range(min(len(sent_times), len(received_times))):
        delays.append((received_times[i] - sent_times[i]) * 1000)  # ms

    avg_delay = round(sum(delays) / len(delays), 3) if delays else 0
    throughput = round(delivered / total_time, 3) if total_time > 0 else 0

    print(f"\nUSERNAME={username}")
    print(f"TOTAL_MESSAGES_SENT={num_messages}")
    print(f"TOTAL_MESSAGES_DELIVERED={delivered}")
    print(f"AVG_DELIVERY_TIME_MS={avg_delay}")
    print(f"THROUGHPUT_MSGS_PER_SEC={throughput}")
    print("STATUS=SUCCESS")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "--auto":
        username = sys.argv[2]
        num_messages = int(sys.argv[3])
        auto_mode(username, num_messages)
    else:
        interactive_mode()
