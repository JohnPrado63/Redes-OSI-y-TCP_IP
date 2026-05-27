#!/usr/bin/env python3
# REQUIERE: sudo python3 lab04_captura_trafico.py
from scapy.all import sniff, IP, TCP, UDP, ICMP, DNS, ARP
import time

estadisticas = {'TCP': 0, 'UDP': 0, 'ICMP': 0, 'ARP': 0, 'OTRO': 0}
inicio = time.time()

def analizar_paquete(pkt):
    """Callback: se llama por cada paquete capturado."""
    timestamp = time.strftime('%H:%M:%S')

    if pkt.haslayer(ARP):
        estadisticas['ARP'] += 1
        print(f'[{timestamp}] ARP  | {pkt[ARP].psrc} -> {pkt[ARP].pdst} | op={pkt[ARP].op}')
        return

    if not pkt.haslayer(IP):
        estadisticas['OTRO'] += 1
        return

    ip_src = pkt[IP].src
    ip_dst = pkt[IP].dst
    ttl    = pkt[IP].ttl
    size   = len(pkt)

    if pkt.haslayer(TCP):
        estadisticas['TCP'] += 1
        flags = pkt[TCP].flags
        sport = pkt[TCP].sport
        dport = pkt[TCP].dport
        print(f'[{timestamp}] TCP  | {ip_src}:{sport} -> {ip_dst}:{dport} | flags={flags} ttl={ttl} size={size}B')

    elif pkt.haslayer(UDP):
        estadisticas['UDP'] += 1
        sport = pkt[UDP].sport
        dport = pkt[UDP].dport
        # Identificar si es DNS
        servicio = 'DNS' if (dport == 53 or sport == 53) else 'UDP'
        print(f'[{timestamp}] {servicio:<4} | {ip_src}:{sport} -> {ip_dst}:{dport} | ttl={ttl} size={size}B')

    elif pkt.haslayer(ICMP):
        estadisticas['ICMP'] += 1
        tipo = pkt[ICMP].type
        nombre = {0: 'Echo Reply', 8: 'Echo Request', 3: 'Unreachable'}.get(tipo, str(tipo))
        print(f'[{timestamp}] ICMP | {ip_src} -> {ip_dst} | tipo={nombre} ttl={ttl}')

    else:
        estadisticas['OTRO'] += 1

print('=== Captura de Trafico de Red ===')
print('Capturando 30 paquetes... (genera trafico: abre un navegador, haz ping, etc.)')
print('Presiona Ctrl+C para detener antes.')
print()

try:
    # Capturar 30 paquetes en cualquier interfaz
    sniff(prn=analizar_paquete, count=30, store=False)
except KeyboardInterrupt:
    pass

duracion = time.time() - inicio
total    = sum(estadisticas.values())
print()
print('=== RESUMEN DE CAPTURA ===')
print(f'Duracion: {duracion:.1f}s | Total paquetes: {total}')
for proto, cnt in estadisticas.items():
    if cnt > 0:
        pct = cnt / total * 100 if total > 0 else 0
        print(f'  {proto:<6}: {cnt:3d} paquetes ({pct:.1f}%)')