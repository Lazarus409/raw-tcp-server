import socket
import select
import gc
import os

# Configure the TCP Socket
def create_tcp_server(host, port):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  
    server_socket.bind((host, port))
    server_socket.listen(5)
    print(f"Server listening on {host}:{port}")
    return server_socket

# Handle Client Connections Efficiently
def handle_connections(server_socket):
    inputs = [server_socket]
    while True:
        try:
            readable, _, _ = select.select(inputs, [], [], 0.1)
            for s in readable:
                if s is server_socket:
                    client_socket, addr = server_socket.accept()
                    print(f"Connection from {addr}")
                    client_socket.setblocking(False)  
                    inputs.append(client_socket)
                else:
                    data = s.recv(1024)
                    if data:
                        message = data.decode().strip()
                        print(f"Received: {data.decode()}")
                        s.sendall(message.encode()) 
                    else:
                        print(f"Closing connection {s.getpeername()}")
                        inputs.remove(s)
                        s.close()
        except Exception as e:
            print(f"Error: {e}")

# Optimize System Settings 
def optimize_system_settings():
    os.system("sysctl -w net.core.rmem_max=16777216")
    os.system("sysctl -w net.core.wmem_max=16777216")

# Minimize Garbage Collection
gc.disable()

if __name__ == "__main__":
    HOST, PORT = "0.0.0.0", 5000
    server = create_tcp_server(HOST, PORT)
    handle_connections(server)
