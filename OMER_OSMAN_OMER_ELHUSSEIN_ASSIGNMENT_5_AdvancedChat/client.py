#!/usr/bin/env python3
 

import socket
import sys
import time
import threading

SERVER_IP   = '10.0.0.1'
SERVER_PORT = 5000


# ── Shared receiver thread 
def receiver_thread(sock, received_times, stop_event, track_prefix=None):
    buf = ''
    while not stop_event.is_set():
        try:
            sock.settimeout(0.5)
            data = sock.recv(4096)
            if not data:
                break
            buf += data.decode()
            while '\n' in buf:
                line, buf = buf.split('\n', 1)
                if not line.strip():
                    continue
                print('Received:')
                print(line)
                if track_prefix and track_prefix in line:
                    received_times.append(time.time())
        except socket.timeout:
            continue
        except:
            break


# ─  Interactive mode 
def interactive_mode():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((SERVER_IP, SERVER_PORT))

    prompt = sock.recv(1024).decode()
    print(prompt, end='')
    username = input().strip()
    sock.sendall(username.encode())

    stop_event = threading.Event()
    t = threading.Thread(
        target=receiver_thread,
        args=(sock, [], stop_event),
        daemon=True)
    t.start()

    print(f'\nYou are now chatting as {username}.')
    print('Commands: /list  /msg <user> <text>  /stats  /help\n')

    try:
        while True:
            msg = input('Client message: ')
            if msg.strip():
                sock.sendall(msg.encode())
    except KeyboardInterrupt:
        pass
    finally:
        stop_event.set()
        sock.close()


# ── Auto/performance mode  
def auto_mode(username, n_broadcast, n_private, private_target=None):
    """
    Sends n_broadcast broadcast messages and n_private private messages.
    Measures delivery time for broadcast messages (where we see our own
    message echoed back).
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((SERVER_IP, SERVER_PORT))
    sock.recv(1024)  # "Enter Username: "
    sock.sendall(username.encode())

    # Wait briefly for welcome/history messages to clear
    time.sleep(0.3)

    received_times = []
    stop_event     = threading.Event()
    t = threading.Thread(
        target=receiver_thread,
        args=(sock, received_times, stop_event, f'[{username}]'),
        daemon=True)
    t.start()

    sent_times = []
    start_time = time.time()

     for i in range(1, n_broadcast + 1):
        msg = f'Broadcast {i} from {username}'
        sent_times.append(time.time())
        sock.sendall(msg.encode())
        time.sleep(0.05)

     if private_target and n_private > 0:
        for i in range(1, n_private + 1):
            msg = f'/msg {private_target} Private {i} from {username}'
            sock.sendall(msg.encode())
            time.sleep(0.05)

    time.sleep(1.5)
    stop_event.set()
    end_time = time.time()
    sock.close()

    delivered   = len(received_times)
    total_time  = end_time - start_time

    delays = []
    for i in range(min(len(sent_times), len(received_times))):
        delays.append((received_times[i] - sent_times[i]) * 1000)

    avg_delay  = round(sum(delays) / len(delays), 3) if delays else 0
    throughput = round((n_broadcast + n_private) / total_time, 3) if total_time > 0 else 0

    print(f'\nUSERNAME={username}')
    print(f'BROADCAST_MESSAGES_SENT={n_broadcast}')
    print(f'PRIVATE_MESSAGES_SENT={n_private}')
    print(f'TOTAL_MESSAGES_DELIVERED={delivered}')
    print(f'AVG_DELIVERY_TIME_MS={avg_delay}')
    print(f'THROUGHPUT_MSGS_PER_SEC={throughput}')
    print('STATUS=SUCCESS')


 if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == '--auto':
        username       = sys.argv[2]
        n_broadcast    = int(sys.argv[3])
        n_private      = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        private_target = sys.argv[5]      if len(sys.argv) > 5 else None
        auto_mode(username, n_broadcast, n_private, private_target)
    else:
        interactive_mode()