import socket, threading, time, json

HOST, PORT = '127.0.0.1', 9500
mensajes_recibidos = 0

def manejar(conn, addr):
    global mensajes_recibidos
    print(f'[TCP-SRV] Cliente conectado: {addr}')
    try:
        while True:
            data = conn.recv(1024).decode().strip()
            if not data:
                break
            mensajes_recibidos += 1
            respuesta = json.dumps({
                'eco': data,
                'timestamp_servidor': time.time(),
                'protocolo': 'TCP',
                'msg_num': mensajes_recibidos
            })
            conn.sendall((respuesta + '\n').encode())
    finally:
        conn.close()
        print(f'[TCP-SRV] Cliente {addr} desconectado')

srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind((HOST, PORT))
srv.listen(5)
print(f'[TCP-SRV] Escuchando en {HOST}:{PORT}')
while True:
    conn, addr = srv.accept()
    threading.Thread(target=manejar, args=(conn, addr), daemon=True).start()