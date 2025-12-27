import socket
import threading

HOST = '127.0.0.1'
PORT = 5000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

print("Server started...")
clients = {}
rooms = {}    
lock = threading.Lock()

def broadcast(room, message, sender=None):
    for client in rooms.get(room, []):
        if client != sender:
            try:
                client.send(message.encode())
            except:
                remove_client(client)

def remove_client(client):
    with lock:
        if client in clients:
            username, room = clients[client]
            rooms[room].remove(client)
            del clients[client]
            client.close()
            broadcast(room, f"{username} left the room")

def handle_client(client):
    try:
        client.send("Enter username: ".encode())
        username = client.recv(1024).decode().strip()

        client.send("Enter room name: ".encode())
        room = client.recv(1024).decode().strip()

        with lock:
            clients[client] = (username, room)
            if room not in rooms:
                rooms[room] = []
            rooms[room].append(client)

        broadcast(room, f"{username} joined the room")

        while True:
            msg = client.recv(1024).decode()
            if not msg:
                break
            broadcast(room, f"{username}: {msg}", client)

    except:
        pass

    remove_client(client)

while True:
    client, addr = server.accept()
    print(f"New connection from {addr}")
    threading.Thread(target=handle_client, args=(client,)).start()
