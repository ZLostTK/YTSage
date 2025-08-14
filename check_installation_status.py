#!/usr/bin/env python3
"""
Script para verificar el estado de la instalación de YTSage
Verifica el host nativo, la extensión y la comunicación.
"""

import os
import json
import subprocess
import socket

def check_native_host():
    """Verifica si el host nativo está instalado correctamente."""
    print("🔍 Verificando host nativo...")
    
    # Verificar archivo del host
    host_script = "ytsage_native_host.py"
    if os.path.exists(host_script):
        print(f"✅ Script del host encontrado: {host_script}")
        
        # Verificar permisos
        if os.access(host_script, os.X_OK):
            print("✅ Script del host tiene permisos de ejecución")
        else:
            print("❌ Script del host NO tiene permisos de ejecución")
            return False
    else:
        print(f"❌ Script del host NO encontrado: {host_script}")
        return False
    
    # Verificar instalación en navegadores
    brave_dir = os.path.expanduser("~/.config/BraveSoftware/Brave-Browser/NativeMessagingHosts")
    chrome_dir = os.path.expanduser("~/.config/google-chrome/NativeMessagingHosts")
    chromium_dir = os.path.expanduser("~/.config/chromium/NativeMessagingHosts")
    
    browsers = [
        ("Brave", brave_dir),
        ("Chrome", chrome_dir),
        ("Chromium", chromium_dir)
    ]
    
    installed_browsers = []
    for browser_name, browser_dir in browsers:
        manifest_path = os.path.join(browser_dir, "com.anxercode.ytsage.json")
        if os.path.exists(manifest_path):
            print(f"✅ Host nativo instalado en {browser_name}")
            installed_browsers.append(browser_name)
            
            # Verificar contenido del manifiesto
            try:
                with open(manifest_path, 'r') as f:
                    manifest = json.load(f)
                    print(f"   📁 Ruta del script: {manifest.get('path', 'No especificada')}")
                    print(f"   🔑 Orígenes permitidos: {manifest.get('allowed_origins', [])}")
            except Exception as e:
                print(f"   ❌ Error leyendo manifiesto: {e}")
        else:
            print(f"❌ Host nativo NO instalado en {browser_name}")
    
    return len(installed_browsers) > 0

def check_ytsage_server():
    """Verifica si el servidor de YTSage está ejecutándose."""
    print("\n🔍 Verificando servidor de YTSage...")
    
    try:
        # Intentar conectar al puerto 60001
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(('localhost', 60001))
        sock.close()
        
        if result == 0:
            print("✅ Servidor de YTSage está ejecutándose en puerto 60001")
            return True
        else:
            print("❌ Servidor de YTSage NO está ejecutándose en puerto 60001")
            return False
    except Exception as e:
        print(f"❌ Error verificando servidor: {e}")
        return False

def check_extension_files():
    """Verifica si los archivos de la extensión existen."""
    print("\n🔍 Verificando archivos de la extensión...")
    
    extension_files = [
        "extension/manifest.json",
        "extension/popup.html",
        "extension/popup.js",
        "extension/icons/icon_16.png",
        "extension/icons/icon_48.png",
        "extension/icons/icon_128.png"
    ]
    
    all_exist = True
    for file_path in extension_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            all_exist = False
    
    return all_exist

def test_native_host_communication():
    """Prueba la comunicación con el host nativo."""
    print("\n🔍 Probando comunicación con el host nativo...")
    
    try:
        # Verificar que el host nativo esté funcionando revisando los logs
        if os.path.exists('/tmp/ytsage_native_host.log'):
            with open('/tmp/ytsage_native_host.log', 'r') as f:
                log_content = f.read()
                if "URL enviada exitosamente" in log_content:
                    print("✅ Host nativo está funcionando (evidenciado por logs)")
                    return True
                else:
                    print("⚠️ Host nativo no muestra actividad reciente en logs")
                    return False
        else:
            print("⚠️ No se encontraron logs del host nativo")
            return False
            
    except Exception as e:
        print(f"❌ Error verificando logs: {e}")
        return False

def main():
    """Función principal de verificación."""
    print("🚀 === Verificación de Instalación de YTSage ===\n")
    
    # Verificar componentes
    host_ok = check_native_host()
    server_ok = check_ytsage_server()
    extension_ok = check_extension_files()
    communication_ok = test_native_host_communication()
    
    # Resumen
    print("\n📊 === RESUMEN ===")
    print(f"Host nativo: {'✅' if host_ok else '❌'}")
    print(f"Servidor YTSage: {'✅' if server_ok else '❌'}")
    print(f"Archivos extensión: {'✅' if extension_ok else '❌'}")
    print(f"Comunicación: {'✅' if communication_ok else '❌'}")
    
    if all([host_ok, server_ok, extension_ok, communication_ok]):
        print("\n🎉 ¡Todo está funcionando correctamente!")
        print("💡 Próximo paso: Instalar la extensión en Brave y probar")
    else:
        print("\n⚠️ Hay problemas que resolver:")
        if not host_ok:
            print("   - Ejecutar: ./install_host.sh")
        if not server_ok:
            print("   - Ejecutar: python3 main.py")
        if not extension_ok:
            print("   - Verificar archivos de la extensión")
        if not communication_ok:
            print("   - Revisar logs del host nativo")

if __name__ == '__main__':
    main()
