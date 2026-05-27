import socket, time, json

HOST, PORT = '127.0.0.1', 9501
mensajes_recibidos = 0

srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
srv.bind((HOST, PORT))
print(f'[UDP-SRV] Escuchando en {HOST}:{PORT}')

while True:
    data, addr = srv.recvfrom(1024)
    mensajes_recibidos += 1
    texto = data.decode().strip()
    respuesta = json.dumps({
        'eco': texto,
        'timestamp_servidor': time.time(),
        'protocolo': 'UDP',
        'msg_num': mensajes_recibidos
    })
    srv.sendto(respuesta.encode(), addr)
