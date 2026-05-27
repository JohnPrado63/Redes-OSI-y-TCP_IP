import socket, json, time

HOST, PORT   = '127.0.0.1', 9501
NUM_MENSAJES = 20
TIMEOUT      = 0.5  # segundos
latencias    = []
perdidos     = 0

c = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
c.settimeout(TIMEOUT)
print(f'[UDP-CLI] Enviando {NUM_MENSAJES} mensajes a {HOST}:{PORT}')
print(f'[UDP-CLI] Timeout por mensaje: {TIMEOUT}s')
print()

for i in range(1, NUM_MENSAJES + 1):
    mensaje = f'Mensaje-{i:03d}'
    t_envio = time.time()
    c.sendto((mensaje + '\n').encode(), (HOST, PORT))
    try:
        raw, _ = c.recvfrom(2048)
        t_llegada = time.time()
        latencia  = (t_llegada - t_envio) * 1000
        latencias.append(latencia)
        resp = json.loads(raw.decode())
        print(f'  [{i:02d}] Eco: {resp["eco"]:<15} | Latencia: {latencia:.3f} ms')
    except socket.timeout:
        perdidos += 1
        print(f'  [{i:02d}] TIMEOUT - paquete perdido o no respondido')

c.close()

recibidos = len(latencias)
print()
print('=== Estadisticas UDP ===')
print(f'  Mensajes enviados   : {NUM_MENSAJES}')
print(f'  Respuestas recibidas: {recibidos}')
print(f'  Perdida/Timeout     : {perdidos} ({perdidos/NUM_MENSAJES*100:.1f}%)')
if latencias:
    print(f'  Latencia minima     : {min(latencias):.3f} ms')
    print(f'  Latencia maxima     : {max(latencias):.3f} ms')
    print(f'  Latencia promedio   : {sum(latencias)/len(latencias):.3f} ms')