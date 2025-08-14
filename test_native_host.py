#!/usr/bin/env python3
"""
Script de prueba para el host nativo de YTSage
Simula la comunicación del navegador con el host nativo.
"""

import subprocess
import struct
import json
import time

def test_native_host():
    """Prueba la comunicación con el host nativo."""
    
    # Mensaje de prueba
    test_message = {
        "action": "test_connection",
        "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "timestamp": "2025-01-13T22:16:38"
    }
    
    # Convertir a JSON
    message_json = json.dumps(test_message)
    message_bytes = message_json.encode('utf-8')
    
    # Crear el mensaje con formato correcto (longitud + contenido)
    message_length = struct.pack('@I', len(message_bytes))
    full_message = message_length + message_bytes
    
    print(f"📤 Enviando mensaje de prueba: {test_message}")
    print(f"📦 Mensaje completo (hex): {full_message.hex()}")
    
    try:
        # Iniciar el host nativo
        process = subprocess.Popen(
            ['python3', 'ytsage_native_host.py'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0
        )
        
        # Enviar mensaje
        process.stdin.write(full_message)
        process.stdin.flush()
        
        print("⏳ Esperando respuesta...")
        
        # Esperar respuesta
        time.sleep(2)
        
        # Leer respuesta
        if process.stdout.readable():
            try:
                # Leer longitud de respuesta
                length_bytes = process.stdout.read(4)
                if length_bytes:
                    response_length = struct.unpack('@I', length_bytes)[0]
                    print(f"📏 Longitud de respuesta: {response_length}")
                    
                    # Leer respuesta
                    response_data = process.stdout.read(response_length)
                    if response_data:
                        response = json.loads(response_data.decode('utf-8'))
                        print(f"✅ Respuesta recibida: {response}")
                    else:
                        print("❌ No se pudo leer la respuesta")
                else:
                    print("❌ No se pudo leer la longitud de la respuesta")
            except Exception as e:
                print(f"❌ Error leyendo respuesta: {e}")
        
        # Verificar stderr para logs
        stderr_output = process.stderr.read()
        if stderr_output:
            print(f"📋 Logs del host:")
            print(stderr_output.decode('utf-8'))
        
        # Terminar proceso
        process.terminate()
        process.wait()
        
    except Exception as e:
        print(f"❌ Error ejecutando host nativo: {e}")

if __name__ == '__main__':
    test_native_host()
