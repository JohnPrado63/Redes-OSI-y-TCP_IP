import socket
import struct
import binascii

def decodificar_ip(raw_bytes):
    """Decodifica los primeros 20 bytes de una cabecera IP v4."""
    if len(raw_bytes) < 20:
        print('Cabecera IP incompleta')
        return None

    # Desempaquetar los 20 bytes de la cabecera IP
    # Formato: !BBHHHBBH4s4s
    #   ! = big-endian (network byte order)
    #   B = unsigned char (1 byte)
    #   H = unsigned short (2 bytes)
    #   s = string (N bytes)
    campos = struct.unpack('!BBHHHBBH4s4s', raw_bytes[:20])

    version_ihl   = campos[0]
    version       = version_ihl >> 4          # Bits mas altos
    ihl           = (version_ihl & 0xF) * 4   # Bits mas bajos * 4 = bytes
    tipo_servicio = campos[1]
    longitud_total= campos[2]
    identificacion= campos[3]
    flags_offset  = campos[4]
    ttl           = campos[5]
    protocolo     = campos[6]
    checksum      = campos[7]
    ip_origen     = socket.inet_ntoa(campos[8])
    ip_destino    = socket.inet_ntoa(campos[9])

    protos = {1: 'ICMP', 6: 'TCP', 17: 'UDP'}
    nombre_proto = protos.get(protocolo, f'Desconocido({protocolo})')

    print('=== Cabecera IP Decodificada ===')
    print(f'  Version          : {version}')
    print(f'  Long. cabecera   : {ihl} bytes')
    print(f'  Long. total pkt  : {longitud_total} bytes')
    print(f'  Identificacion   : {identificacion}')
    print(f'  TTL              : {ttl}')
    print(f'  Protocolo        : {nombre_proto}')
    print(f'  Checksum         : {hex(checksum)}')
    print(f'  IP Origen        : {ip_origen}')
    print(f'  IP Destino       : {ip_destino}')
    return protocolo, ihl

def decodificar_tcp(raw_bytes, offset):
    """Decodifica la cabecera TCP a partir del offset dado."""
    tcp_raw = raw_bytes[offset:offset+20]
    if len(tcp_raw) < 20:
        print('Cabecera TCP incompleta')
        return

    campos = struct.unpack('!HHLLBBHHH', tcp_raw)
    puerto_origen  = campos[0]
    puerto_destino = campos[1]
    seq_num        = campos[2]
    ack_num        = campos[3]
    data_offset    = (campos[4] >> 4) * 4
    flags          = campos[5]
    ventana        = campos[6]
    checksum       = campos[7]

    # Decodificar flags individuales
    flag_urg = (flags >> 5) & 1
    flag_ack = (flags >> 4) & 1
    flag_psh = (flags >> 3) & 1
    flag_rst = (flags >> 2) & 1
    flag_syn = (flags >> 1) & 1
    flag_fin = (flags >> 0) & 1

    flags_str = ''
    if flag_syn: flags_str += 'SYN '
    if flag_ack: flags_str += 'ACK '
    if flag_fin: flags_str += 'FIN '
    if flag_rst: flags_str += 'RST '
    if flag_psh: flags_str += 'PSH '

    print('=== Cabecera TCP Decodificada ===')
    print(f'  Puerto Origen    : {puerto_origen}')
    print(f'  Puerto Destino   : {puerto_destino}')
    print(f'  Numero Secuencia : {seq_num}')
    print(f'  Numero ACK       : {ack_num}')
    print(f'  Long. cabecera   : {data_offset} bytes')
    print(f'  Flags activos    : {flags_str.strip()}')
    print(f'  Tamano ventana   : {ventana} bytes')
    print(f'  Checksum         : {hex(checksum)}')

#  Capturar UN paquete TCP real y decodificarlo 
print('Capturando 1 paquete TCP para decodificar...')
print('(Genera trafico TCP: ping a google en otra terminal)')
print()

# Socket RAW para recibir paquetes IP crudos
try:
    s = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(0x0800))
    for _ in range(50):  # Intentar hasta 50 paquetes para encontrar TCP
        raw_pkt = s.recv(65535)
        # Saltar la cabecera Ethernet (14 bytes)
        ip_raw = raw_pkt[14:]
        if len(ip_raw) < 20:
            continue
        version = ip_raw[0] >> 4
        if version != 4:
            continue
        protocolo = ip_raw[9]
        if protocolo == 6:   # TCP
            print(f'Paquete TCP encontrado ({len(raw_pkt)} bytes totales)')
            print(f'Bytes crudos (primeros 40): {binascii.hexlify(ip_raw[:40])}')
            print()
            resultado = decodificar_ip(ip_raw)
            if resultado:
                proto, ihl = resultado
                print()
                decodificar_tcp(ip_raw, ihl)
            break
    s.close()
except PermissionError:
    print('ERROR: Ejecuta con sudo: sudo python3 lab04_decodificar_ip.py')