# 🌐 Calculadora IP — Redes de Comunicación

Proyecto académico para el curso de **Redes de Comunicación**.  
Herramienta de línea de comandos en Python que realiza:

- ✅ Conversión **IPv4 → IPv6** (Mapped, Compatible, 6to4)
- ✅ Conversión **IPv6 → IPv4**
- ✅ Cálculo de **subredes IPv4** (división igual y VLSM)
- ✅ Cálculo de **subredes IPv6**
- ✅ Análisis completo de una dirección

---

## 📋 Requisitos

- Python **3.6 o superior**
- No requiere librerías externas (usa solo `ipaddress` de la librería estándar)

---

## 🚀 Cómo ejecutar en VS Code

### Opción A — Terminal integrado
1. Abre la carpeta `calculadora_ip` en VS Code (`File → Open Folder`)
2. Abre el terminal: `` Ctrl + ` ``
3. Ejecuta:
```bash
python calculadora_ip.py
```

### Opción B — Botón Run (▶)
1. Abre `calculadora_ip.py` en VS Code
2. Presiona el botón **▶ Run Python File** (arriba a la derecha)

---

## 🧪 Ejemplos de uso

### Conversión IPv4 → IPv6
```
IPv4 ingresada : 192.168.1.1
IPv4-Mapped    : ::ffff:192.168.1.1
IPv4-Compatible: ::192.168.1.1
Túnel 6to4     : 2002:c0a8:0101::1
```

### Subredes IPv4 (Clase C / 4 subredes)
```
Red: 192.168.1.0/24  →  4 subredes de /26
Subred 1: 192.168.1.0/26   (62 hosts)
Subred 2: 192.168.1.64/26  (62 hosts)
Subred 3: 192.168.1.128/26 (62 hosts)
Subred 4: 192.168.1.192/26 (62 hosts)
```

### VLSM
```
Red base: 172.16.0.0/16
Requerimiento: [500, 250, 100, 50] hosts
→ Asignación optimizada por tamaño
```

---

## 📁 Estructura
```
calculadora_ip/
├── calculadora_ip.py   ← Archivo principal
└── README.md           ← Este archivo
```

---

## 👨‍💻 Autor
Proyecto para el curso de Redes de Comunicación
