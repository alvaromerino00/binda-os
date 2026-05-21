import subprocess
import sys

# Forzar salida en tiempo real leyendo caracter por caracter
cmd = [
    "ssh",
    "-tt",
    "-p", "443",
    "-o", "StrictHostKeyChecking=no",
    "-o", "ServerAliveInterval=30",
    "-R", "80:localhost:8501",
    "free@a.pinggy.io"
]
print("Iniciando tunel de Pinggy sobre el puerto 443 leyendo caracter por caracter...", flush=True)

process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

while True:
    char = process.stdout.read(1)
    if not char:
        break
    sys.stdout.write(char)
    sys.stdout.flush()
