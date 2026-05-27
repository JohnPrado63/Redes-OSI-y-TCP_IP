#!/usr/bin/env python3
# sudo python3 lab04_ping_python.py
import socket, struct, time, os, sys

def calcular_checksum(datos):
    """Calculo del checksum para la cabecera ICMP."""
    if len(datos) % 2 != 0:
        datos += b'\x00'
    suma = 0
    for i in range(0, len(datos), 2):
        palabra = (datos[i] << 8) + datos[i+1]
        suma   += palabra
    while suma >> 16:
        suma = (suma & 0xFFFF) + (suma >> 16)
    return ~suma & 0xFFFF

def hacer_ping(destino, num_pings=5):
    try:
        ip_destino = socket.gethostbyname(destino)
    except socket.gaierror:
        print(f'No se puede resolver: {destino}')
        return

    print(f'PING {destino} ({ip_destino}):')
    rtts = []

    for seq in range(1, num_pings + 1):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_ICMP)
            s.settimeout(2)

            # Construir paquete ICMP Echo Request (tipo 8)
            id_proceso = os.getpid() & 0xFFFF
            cabecera   = struct.pack('!BBHHH', 8, 0, 0, id_proceso, seq)
            datos      = b'PingSD' * 4  # 24 bytes de datos
            checksum   = calcular_checksum(cabecera + datos)
            paquete    = struct.pack('!BBHHH', 8, 0, checksum, id_proceso, seq) + datos

            t_inicio = time.time()
            s.sendto(paquete, (ip_destino, 0))

            # Recibir Echo Reply (tipo 0)
            while True:
                raw, addr = s.recvfrom(1024)
                t_fin  = time.time()
                # Saltar cabecera IP (20 bytes) para llegar a ICMP
                icmp   = raw[20:]
                tipo   = icmp[0]
                if tipo == 0:   # Echo Reply
                    rtt = (t_fin - t_inicio) * 1000
                    rtts.append(rtt)
                    print(f'  64 bytes de {addr[0]}: icmp_seq={seq} ttl=64 tiempo={rtt:.3f} ms')
                    break

            s.close()
            time.sleep(0.5)

        except socket.timeout:
            print(f'  Request timeout para icmp_seq={seq}')
        except Exception as e:
            print(f'  Error: {e}')

    if rtts:
        print()
        print(f'--- Estadisticas de ping para {destino} ---')
        print(f'{num_pings} transmitidos, {len(rtts)} recibidos, {num_pings-len(rtts)} perdidos')
        print(f'rtt min/avg/max = {min(rtts):.3f}/{sum(rtts)/len(rtts):.3f}/{max(rtts):.3f} ms')

if __name__ == '__main__':
    destino = sys.argv[1] if len(sys.argv) > 1 else '8.8.8.8'
    hacer_ping(destino, num_pings=5)