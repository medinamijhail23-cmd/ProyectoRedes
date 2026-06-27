"""
╔══════════════════════════════════════════════════════════════════╗
║          CALCULADORA IP - IPv4 ↔ IPv6 + Subredes               ║
║          Proyecto: Redes de Comunicación                        ║
╚══════════════════════════════════════════════════════════════════╝
"""

import ipaddress
import socket
import struct


# ─────────────────────────────────────────────
#  UTILIDADES DE FORMATO
# ─────────────────────────────────────────────

def separador(titulo="", caracter="═", largo=65):
    if titulo:
        espacio = (largo - len(titulo) - 2) // 2
        print(f"\n{'═' * espacio} {titulo} {'═' * espacio}")
    else:
        print("═" * largo)

def header():
    print("\n" + "╔" + "═" * 63 + "╗")
    print("║" + "   🌐  CALCULADORA IP — Redes de Comunicación  🌐".center(63) + "║")
    print("╚" + "═" * 63 + "╝")


# ─────────────────────────────────────────────
#  1. CONVERSIÓN IPv4 → IPv6
# ─────────────────────────────────────────────

def ipv4_a_ipv6(ipv4_str):
    """Convierte una dirección IPv4 a su representación IPv6."""
    separador("IPv4 → IPv6")
    try:
        ip = ipaddress.IPv4Address(ipv4_str)

        # Método 1: IPv4-Mapped (::ffff:x.x.x.x)
        ipv6_mapped = ipaddress.IPv6Address(f"::ffff:{ipv4_str}")

        # Método 2: IPv4-Compatible (deprecated, pero didáctico)
        ipv6_compat = ipaddress.IPv6Address(f"::{ipv4_str}")

        # Método 3: Representación hexadecimal pura
        entero = int(ip)
        hex_repr = format(entero, '08x')
        hex_ipv6 = f"2002:{hex_repr[:4]}:{hex_repr[4:]}::1"  # 6to4

        print(f"\n  📌 IPv4 original     : {ipv4_str}")
        print(f"\n  🔹 IPv4-Mapped  (RFC 4291) : {ipv6_mapped}")
        print(f"     Forma expandida           : {ipv6_mapped.exploded}")
        print(f"\n  🔹 IPv4-Compatible (legacy) : {ipv6_compat}")
        print(f"     Forma expandida           : {ipv6_compat.exploded}")
        print(f"\n  🔹 Túnel 6to4 (RFC 3056)   : {hex_ipv6}")

        # Bytes
        print(f"\n  📦 Representación en bytes (IPv4-Mapped):")
        bytes_val = ipv6_mapped.packed
        grupos = [f"{bytes_val[i]:02X}{bytes_val[i+1]:02X}" for i in range(0, 16, 2)]
        print(f"     {':'.join(grupos)}")

        return ipv6_mapped

    except ValueError as e:
        print(f"  ❌ Error: {e}")
        return None


# ─────────────────────────────────────────────
#  2. CONVERSIÓN IPv6 → IPv4
# ─────────────────────────────────────────────

def ipv6_a_ipv4(ipv6_str):
    """Convierte una dirección IPv6 (mapped/compatible) a IPv4."""
    separador("IPv6 → IPv4")
    try:
        ip6 = ipaddress.IPv6Address(ipv6_str)

        # Verificar si tiene IPv4 embebida
        if ip6.ipv4_mapped:
            ipv4 = ip6.ipv4_mapped
            tipo = "IPv4-Mapped"
        elif ip6.ipv4_compatible:
            ipv4 = ip6.ipv4_compatible
            tipo = "IPv4-Compatible"
        else:
            # Intentar extraer los últimos 32 bits
            entero = int(ip6)
            ipv4_int = entero & 0xFFFFFFFF
            ipv4 = ipaddress.IPv4Address(ipv4_int)
            tipo = "Últimos 32 bits"

        print(f"\n  📌 IPv6 original  : {ipv6_str}")
        print(f"     Expandida      : {ip6.exploded}")
        print(f"     Comprimida     : {ip6.compressed}")
        print(f"\n  🔹 IPv4 extraída ({tipo}): {ipv4}")
        print(f"     Tipo de IPv4              : {'Privada' if ipv4.is_private else 'Pública'}")

        return ipv4

    except ValueError as e:
        print(f"  ❌ Error: {e}")
        return None


# ─────────────────────────────────────────────
#  3. CÁLCULO DE SUBREDES — IPv4
# ─────────────────────────────────────────────

def calcular_subredes_ipv4(red_str, num_subredes=None, hosts_por_subred=None):
    """Calcula información completa de subredes IPv4."""
    separador("Subredes IPv4")
    try:
        red = ipaddress.IPv4Network(red_str, strict=False)

        print(f"\n  📌 Red original    : {red}")
        print(f"  📍 Dirección       : {red.network_address}")
        print(f"  🔲 Máscara         : {red.netmask}  (/{red.prefixlen})")
        print(f"  🔲 Máscara wildcard: {red.hostmask}")
        print(f"  📡 Broadcast       : {red.broadcast_address}")
        print(f"  💻 Hosts disponibles: {red.num_addresses - 2:,}")
        print(f"  🏷️  Clase           : {_clase_ipv4(red.network_address)}")
        print(f"  🔒 Tipo            : {'Privada' if red.is_private else 'Pública'}")

        # Tabla de hosts
        hosts = list(red.hosts())
        if hosts:
            print(f"\n  🖥️  Primer host     : {hosts[0]}")
            print(f"  🖥️  Último host     : {hosts[-1]}")

        # División en subredes
        if num_subredes:
            import math
            bits_extra = math.ceil(math.log2(num_subredes))
            nuevo_prefix = red.prefixlen + bits_extra
            if nuevo_prefix > 30:
                print(f"\n  ⚠️  No es posible crear {num_subredes} subredes con esta red.")
                return

            subredes = list(red.subnets(prefixlen_diff=bits_extra))
            print(f"\n  ┌─ División en {len(subredes)} subredes (/{nuevo_prefix}) ──────────────────")
            print(f"  │  {'#':<4} {'Red':<20} {'Primer Host':<18} {'Último Host':<18} {'Broadcast'}")
            print(f"  │  {'─'*4} {'─'*19} {'─'*17} {'─'*17} {'─'*15}")
            for i, sub in enumerate(subredes[:16]):
                hs = list(sub.hosts())
                primer = str(hs[0]) if hs else "-"
                ultimo = str(hs[-1]) if hs else "-"
                print(f"  │  {i+1:<4} {str(sub):<20} {primer:<18} {ultimo:<18} {sub.broadcast_address}")
            if len(subredes) > 16:
                print(f"  │  ... y {len(subredes)-16} subredes más")
            print(f"  └{'─'*62}")

        # VLSM si se piden hosts por subred
        if hosts_por_subred:
            _calcular_vlsm(red, hosts_por_subred)

    except ValueError as e:
        print(f"  ❌ Error: {e}")


def _clase_ipv4(ip):
    primer = int(str(ip).split('.')[0])
    if primer < 128:   return "A"
    elif primer < 192: return "B"
    elif primer < 224: return "C"
    elif primer < 240: return "D (Multicast)"
    else:               return "E (Experimental)"


def _calcular_vlsm(red_base, lista_hosts):
    """Variable Length Subnet Masking."""
    print(f"\n  ┌─ VLSM — Asignación por requerimiento de hosts ──────────────")
    lista_ordenada = sorted(enumerate(lista_hosts, 1), key=lambda x: x[1], reverse=True)
    red_actual = red_base
    print(f"  │  {'#':<4} {'Hosts req.':<12} {'Red asignada':<22} {'Máscara':<17} {'Hosts reales'}")
    print(f"  │  {'─'*4} {'─'*11} {'─'*21} {'─'*16} {'─'*12}")
    for orig_idx, h in lista_ordenada:
        import math
        bits = math.ceil(math.log2(h + 2))
        prefixlen = 32 - bits
        if prefixlen < red_actual.prefixlen:
            print(f"  │  {orig_idx:<4} {h:<12} ❌ Sin espacio suficiente")
            continue
        try:
            sub = ipaddress.IPv4Network(f"{red_actual.network_address}/{prefixlen}", strict=False)
            hosts_reales = sub.num_addresses - 2
            print(f"  │  {orig_idx:<4} {h:<12} {str(sub):<22} {str(sub.netmask):<17} {hosts_reales}")
            siguiente = sub.broadcast_address + 1
            red_actual = ipaddress.IPv4Network(f"{siguiente}/{red_actual.prefixlen}", strict=False)
        except Exception:
            print(f"  │  {orig_idx:<4} {h:<12} ❌ Error en asignación")
    print(f"  └{'─'*62}")


# ─────────────────────────────────────────────
#  4. CÁLCULO DE SUBREDES — IPv6
# ─────────────────────────────────────────────

def calcular_subredes_ipv6(red_str, num_subredes=None):
    """Calcula información de subredes IPv6."""
    separador("Subredes IPv6")
    try:
        red = ipaddress.IPv6Network(red_str, strict=False)

        print(f"\n  📌 Red original    : {red.compressed}")
        print(f"     Expandida      : {red.exploded}")
        print(f"  📍 Dirección red  : {red.network_address.compressed}")
        print(f"  🔲 Prefijo        : /{red.prefixlen}")
        print(f"  💻 Total de IPs   : {red.num_addresses:,}")
        print(f"  🔒 Global Unicast : {'Sí' if red.is_global else 'No'}")
        print(f"  🔗 Link-local     : {'Sí' if red.is_link_local else 'No'}")
        print(f"  📡 Multicast      : {'Sí' if red.is_multicast else 'No'}")

        if num_subredes:
            import math
            bits_extra = math.ceil(math.log2(num_subredes))
            nuevo_prefix = red.prefixlen + bits_extra
            if nuevo_prefix > 128:
                print(f"\n  ⚠️  No es posible crear {num_subredes} subredes.")
                return

            subredes = list(red.subnets(prefixlen_diff=bits_extra))
            print(f"\n  ┌─ División en {len(subredes)} subredes (/{nuevo_prefix}) ──────────────────")
            print(f"  │  {'#':<4} {'Red (comprimida)':<45} {'Hosts'}")
            print(f"  │  {'─'*4} {'─'*44} {'─'*20}")
            for i, sub in enumerate(subredes[:10]):
                print(f"  │  {i+1:<4} {str(sub.compressed):<45} {sub.num_addresses:,}")
            if len(subredes) > 10:
                print(f"  │  ... y {len(subredes)-10} subredes más")
            print(f"  └{'─'*62}")

    except ValueError as e:
        print(f"  ❌ Error: {e}")


# ─────────────────────────────────────────────
#  5. MODO INTERACTIVO
# ─────────────────────────────────────────────

def menu():
    header()
    print("""
  ┌─────────────────────────────────────────────────────────┐
  │  1. Convertir IPv4 → IPv6                               │
  │  2. Convertir IPv6 → IPv4                               │
  │  3. Calcular subredes IPv4                              │
  │  4. Calcular subredes IPv6                              │
  │  5. Análisis completo (IPv4 + conversión + subredes)    │
  │  6. Demo automático (ejemplos predefinidos)             │
  │  0. Salir                                               │
  └─────────────────────────────────────────────────────────┘""")


def demo_automatico():
    """Ejecuta ejemplos predefinidos para demostración."""
    separador("DEMO AUTOMÁTICO — Ejemplos Predefinidos")

    print("\n  Ejemplo 1: Dirección pública")
    ipv4_a_ipv6("8.8.8.8")

    print("\n  Ejemplo 2: Red privada Clase C con 4 subredes")
    calcular_subredes_ipv4("192.168.1.0/24", num_subredes=4)

    print("\n  Ejemplo 3: Red privada Clase B con VLSM")
    calcular_subredes_ipv4("172.16.0.0/16", hosts_por_subred=[500, 250, 100, 50])

    print("\n  Ejemplo 4: Conversión IPv6 → IPv4")
    ipv6_a_ipv4("::ffff:192.168.0.1")

    print("\n  Ejemplo 5: Subredes IPv6")
    calcular_subredes_ipv6("2001:db8::/32", num_subredes=8)

    separador()


def analisis_completo(ipv4_str):
    """Análisis completo de una dirección IPv4."""
    separador(f"ANÁLISIS COMPLETO — {ipv4_str}")
    ipv4_a_ipv6(ipv4_str)
    try:
        ip = ipaddress.IPv4Address(ipv4_str)
        primer = int(str(ip).split('.')[0])
        if primer < 128:
            red_str = f"{str(ip).rsplit('.', 3)[0]}.0.0.0/8"
        elif primer < 192:
            red_str = f"{'.'.join(str(ip).split('.')[:2])}.0.0/16"
        else:
            red_str = f"{'.'.join(str(ip).split('.')[:3])}.0/24"
        calcular_subredes_ipv4(red_str, num_subredes=4)
    except Exception:
        pass


def main():
    demo_automatico()  # Mostrar demo al arrancar

    while True:
        menu()
        opcion = input("\n  👉 Selecciona una opción: ").strip()

        if opcion == "0":
            print("\n  👋 ¡Hasta luego! Proyecto de Redes de Comunicación.\n")
            break

        elif opcion == "1":
            ip = input("  Ingresa la dirección IPv4: ").strip()
            ipv4_a_ipv6(ip)

        elif opcion == "2":
            ip = input("  Ingresa la dirección IPv6: ").strip()
            ipv6_a_ipv4(ip)

        elif opcion == "3":
            red = input("  Ingresa la red IPv4 (ej. 192.168.1.0/24): ").strip()
            modo = input("  ¿Dividir en subredes iguales (S) o VLSM (V)? ").strip().upper()
            if modo == "S":
                n = int(input("  ¿Cuántas subredes? "))
                calcular_subredes_ipv4(red, num_subredes=n)
            elif modo == "V":
                h_str = input("  Hosts por subred (separados por coma): ")
                hosts = [int(x.strip()) for x in h_str.split(",")]
                calcular_subredes_ipv4(red, hosts_por_subred=hosts)
            else:
                calcular_subredes_ipv4(red)

        elif opcion == "4":
            red = input("  Ingresa la red IPv6 (ej. 2001:db8::/32): ").strip()
            n_str = input("  ¿Cuántas subredes? (Enter para omitir): ").strip()
            n = int(n_str) if n_str.isdigit() else None
            calcular_subredes_ipv6(red, num_subredes=n)

        elif opcion == "5":
            ip = input("  Ingresa la dirección IPv4: ").strip()
            analisis_completo(ip)

        elif opcion == "6":
            demo_automatico()

        else:
            print("  ⚠️  Opción no válida.")

        input("\n  Presiona Enter para continuar...")


if __name__ == "__main__":
    main()
