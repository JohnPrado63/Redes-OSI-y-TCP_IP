import socket, json, time

HOST, PORT    = '127.0.0.1', 9500
NUM_MENSAJES  = 20
latencias     = []

c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
c.connect((HOST, PORT))
print(f'[TCP-CLI] Conectado. Enviando {NUM_MENSAJES} mensajes...')
print()

for i in range(1, NUM_MENSAJES + 1):
    mensaje  = f'Mensaje-{i:03d}'
    t_envio  = time.time()
    c.sendall((mensaje + '\n').encode())
    raw      = c.recv(2048).decode().strip()
    t_llegada = time.time()
    latencia  = (t_llegada - t_envio) * 1000  # ms
    latencias.append(latencia)
    resp = json.loads(raw)
    print(f'  [{i:02d}] Eco: {resp["eco"]:<15} | Latencia: {latencia:.3f} ms')

c.close()

print()
print('=== Estadisticas TCP ===')
print(f'  Mensajes enviados   : {NUM_MENSAJES}')
print(f'  Mensajes recibidos  : {len(latencias)}')
print(f'  Perdida             : {NUM_MENSAJES - len(latencias)} ({(NUM_MENSAJES-len(latencias))/NUM_MENSAJES*100:.1f}%)')
print(f'  Latencia minima     : {min(latencias):.3f} ms')
print(f'  Latencia maxima     : {max(latencias):.3f} ms')
print(f'  Latencia promedio   : {sum(latencias)/len(latencias):.3f} ms')