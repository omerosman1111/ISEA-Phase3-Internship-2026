import socket
import threading
import datetime

HOST = '0.0.0.0'
PORT = 5000

# Shared state across threads — protected by a lock
clients = {}          # socket -> username
clients_lock = threading.Lock()

SERVER_LOG = "server_log.txt"
CHAT_LOG   = "chat_log.txt"

# One write at a time using a lock (avoids interleaved/garbled log lines)
log_lock = threading.Lock()


def log_server_event(event, username, client_ip):
    """timestamp,EVENT,username,client_ip"""
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    line = f"{ts},{event},{username},{client_ip}\n"
    with log_lock:
        with open(SERVER_LOG, "a") as f:
            f.write(line)
    print(line.strip())


def log_chat_message(username, message):
    """timestamp,username,message"""
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    line = f"{ts},{username},{message}\n"
    with log_lock:
        with open(CHAT_LOG, "a") as f:
            f.write(line)


def broadcast(message):
    """Send a message to every currently connected client."""
    with clients_lock:
        for client_sock in list(clients.keys()):
            try:
                client_sock.sendall(message.encode())
            except:
                pass  # broken socket; cleanup happens in handle_client


def handle_client(client_sock, addr):
    client_ip = addr[0]
    username = None

    try:
        # ── Registration step ──────────────────────────────
        client_sock.sendall("Enter Username: ".encode())
        username = client_sock.recv(1024).decode().strip()

        if not username:
            client_sock.close()
            return

        with clients_lock:
            clients[client_sock] = username

        log_server_event("CONNECTED", username, client_ip)

        # ── Message loop ───────────────────────────────────
        while True:
            data = client_sock.recv(1024)
            if not data:
                break  # client disconnected

            message = data.decode().strip()
            if message == "":
                continue

            log_chat_message(username, message)

            # Broadcast formatted message to ALL clients (including sender)
            formatted = f"[{username}] {message}\n"
            broadcast(formatted)

    except Exception as e:
        print(f"Error handling {username}: {e}")

    finally:
        with clients_lock:
            if client_sock in clients:
                del clients[client_sock]
        if username:
            log_server_event("DISCONNECTED", username, client_ip)
        client_sock.close()


def main():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((HOST, PORT))
    server_sock.listen(10)

    print(f"Chat server listening on port {PORT} ...")

    try:
        while True:
            client_sock, addr = server_sock.accept()
            # One thread per client -> concurrent handling
            t = threading.Thread(target=handle_client, args=(client_sock, addr), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\nServer shutting down...")
    finally:
        server_sock.close()


if __name__ == "__main__":
    main()
