import select
import socket
import errno
import gc

# Configure the TCP Socket with reuse and no-delay
import socket

def create_tcp_server(host, port):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 16777216)  
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 16777216)  
    server_socket.bind((host, port))
    server_socket.listen(5)
    print(f"Server listening on {host}:{port}")
    return server_socket


# Handle Client Connections with non-blocking I/O and proper send handling
def handle_connections(server_socket):
    inputs = [server_socket]
    outputs = []
    message_queues = {}

    while True:
        readable, writable, exceptional = select.select(
            inputs, outputs, inputs, 0.01  )

        # Handle readable sockets
        for s in readable:
            if s is server_socket:
                client_socket, addr = server_socket.accept()
                print(f"Connection from {addr}")
                client_socket.setblocking(False) 
                inputs.append(client_socket)
                message_queues[client_socket] = []
            else:
                try:
                    data = s.recv(4096)
                    if data:
                        # Add to output queue
                        message_queues[s].append(data)
                        if s not in outputs:
                            outputs.append(s)
                    else:
                        # Connection closed
                        if s in outputs:
                            outputs.remove(s)
                        inputs.remove(s)
                        s.close()
                        del message_queues[s]
                except socket.error as e:
                    if e.errno != errno.EAGAIN and e.errno != errno.EWOULDBLOCK:
                        # Handle unexpected errors
                        print(f"Error: {e}")
                        if s in outputs:
                            outputs.remove(s)
                        inputs.remove(s)
                        s.close()
                        del message_queues[s]

        # Handle writable sockets
        for s in writable:
            if message_queues[s]:
                try:
                    next_msg = message_queues[s][0]
                    sent = s.send(next_msg)
                    if sent == len(next_msg):
                        message_queues[s].pop(0)
                    else:
                        # Keep remaining data
                        message_queues[s][0] = next_msg[sent:]
                except socket.error as e:
                    if e.errno != errno.EAGAIN and e.errno != errno.EWOULDBLOCK:
                        print(f"Error: {e}")
                    outputs.remove(s)
                    if not message_queues[s]:
                        del message_queues[s]

        # Handle exceptional conditions
        for s in exceptional:
            inputs.remove(s)
            if s in outputs:
                outputs.remove(s)
            s.close()
            del message_queues[s]


# Initialize server
if __name__ == "__main__":
    gc.disable()  
    server = create_tcp_server('0.0.0.0', 9999)
    handle_connections(server)