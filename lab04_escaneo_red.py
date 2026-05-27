#!/usr/bin/env python3
# sudo python3 lab04_escaneo_red.py
from scapy.all import ARP, Ether, srp
import socket, struct, time

def obtener_red_local():
    """Obtiene la IP de la interfaz principal."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        # Asumir mascara /24 para simplificar
        partes = ip.split('.')
        red    = f'{partes[0]}.{partes[1]}.{partes[2]}.0/24'
        return ip, red
    except:
        return '127.0.0.1', '127.0.0.0/8'

def escanear_red(red):
    """Envia peticiones ARP a toda la subred y colecta respuestas."""
    print(f'Escaneando red: {red}')
    print('Enviando paquetes ARP broadcast...')
    print()

    # Crear paquete ARP broadcast
    arp  = ARP(pdst=red)
    eth  = Ether(dst='ff:ff:ff:ff:ff:ff')  # Broadcast Ethernet
    pkt  = eth / arp

    inicio    = time.time()
    resultado = srp(pkt, timeout=3, verbose=False)[0]
    duracion  = time.time() - inicio

    dispositivos = []
    for enviado, recibido in resultado:
        dispositivos.append({
            'ip'  : recibido.psrc,
            'mac' : recibido.hwsrc,
        })

    # Ordenar por IP
    dispositivos.sort(key=lambda x: [int(p) for p in x['ip'].split('.')])

    print(f'{'IP':<18} {'MAC':<20} {'Fabricante (estimado)'}')
    print('-' * 60)

    # Prefijos MAC comunes (primeros 3 bytes = OUI del fabricante)
    fabricantes = {
        '00:50:56': 'VMware', 'dc:a6:32': 'Raspberry Pi',
        'b8:27:eb': 'Raspberry Pi', '00:0c:29': 'VMware VM',
        '00:1a:a0': 'Dell', '3c:22:fb': 'Apple', 'f4:d4:88': 'Intel',
    }

    for d in dispositivos:
        mac     = d['mac'].lower()
        oui     = mac[:8]
        fab     = fabricantes.get(oui, 'Desconocido')
        print(f'{d["ip"]:<18} {d["mac"]:<20} {fab}')

    print()
    print(f'Dispositivos encontrados: {len(dispositivos)} | Tiempo: {duracion:.1f}s')
    return dispositivos

if __name__ == '__main__':
    mi_ip, red = obtener_red_local()
    print(f'Tu IP: {mi_ip}')
    print()
    escanear_red(red)