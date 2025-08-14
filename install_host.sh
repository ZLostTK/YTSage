#!/bin/bash

# Script de instalación del host nativo de YTSage
# Este script registra el host nativo en Chrome y Firefox

set -e

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== Instalador del Host Nativo de YTSage ===${NC}"

# Obtener la ruta del directorio actual
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo -e "${YELLOW}Directorio del proyecto: $SCRIPT_DIR${NC}"

# Verificar que el script del host nativo existe
HOST_SCRIPT="$SCRIPT_DIR/ytsage_native_host.py"
if [ ! -f "$HOST_SCRIPT" ]; then
    echo -e "${RED}Error: No se encontró el script ytsage_native_host.py${NC}"
    exit 1
fi

# Verificar que el manifiesto existe
MANIFEST_FILE="$SCRIPT_DIR/ytsage_host_manifest.json"
if [ ! -f "$MANIFEST_FILE" ]; then
    echo -e "${RED}Error: No se encontró el archivo ytsage_host_manifest.json${NC}"
    exit 1
fi

# Crear una copia temporal del manifiesto con la ruta correcta
TEMP_MANIFEST="/tmp/ytsage_host_manifest_temp.json"
cp "$MANIFEST_FILE" "$TEMP_MANIFEST"

# Reemplazar la ruta en el manifiesto
sed -i "s|/home/anxercode/Escritorio/YTSage/ytsage_native_host.py|$HOST_SCRIPT|g" "$TEMP_MANIFEST"

echo -e "${YELLOW}Manifiesto actualizado con la ruta correcta${NC}"

# Dar permisos de ejecución al script
chmod +x "$HOST_SCRIPT"
echo -e "${GREEN}Permisos de ejecución otorgados al script${NC}"

# Función para instalar en Chrome
install_chrome() {
    local chrome_dir="$HOME/.config/google-chrome/NativeMessagingHosts"
    if [ ! -d "$chrome_dir" ]; then
        mkdir -p "$chrome_dir"
        echo -e "${YELLOW}Creado directorio: $chrome_dir${NC}"
    fi
    
    cp "$TEMP_MANIFEST" "$chrome_dir/com.anxercode.ytsage.json"
    echo -e "${GREEN}Host nativo instalado para Chrome${NC}"
}

# Función para instalar en Chromium
install_chromium() {
    local chromium_dir="$HOME/.config/chromium/NativeMessagingHosts"
    if [ ! -d "$chromium_dir" ]; then
        mkdir -p "$chromium_dir"
        echo -e "${YELLOW}Creado directorio: $chromium_dir${NC}"
    fi
    
    cp "$TEMP_MANIFEST" "$chromium_dir/com.anxercode.ytsage.json"
    echo -e "${GREEN}Host nativo instalado para Chromium${NC}"
}

# Función para instalar en Brave
install_brave() {
    local brave_dir="$HOME/.config/BraveSoftware/Brave-Browser/NativeMessagingHosts"
    if [ ! -d "$brave_dir" ]; then
        mkdir -p "$brave_dir"
        echo -e "${YELLOW}Creado directorio: $brave_dir${NC}"
    fi
    
    cp "$TEMP_MANIFEST" "$brave_dir/com.anxercode.ytsage.json"
    echo -e "${GREEN}Host nativo instalado para Brave${NC}"
}

# Función para instalar en Firefox
install_firefox() {
    local firefox_dir="$HOME/.mozilla/native-messaging-hosts"
    if [ ! -d "$firefox_dir" ]; then
        mkdir -p "$firefox_dir"
        echo -e "${YELLOW}Creado directorio: $firefox_dir${NC}"
    fi
    
    cp "$TEMP_MANIFEST" "$firefox_dir/com.anxercode.ytsage.json"
    echo -e "${GREEN}Host nativo instalado para Firefox${NC}"
}

# Detectar y instalar en navegadores disponibles
echo -e "${YELLOW}Instalando host nativo...${NC}"

# Chrome
if command -v google-chrome &> /dev/null || [ -d "$HOME/.config/google-chrome" ]; then
    install_chrome
fi

# Chromium
if command -v chromium-browser &> /dev/null || [ -d "$HOME/.config/chromium" ]; then
    install_chromium
fi

# Brave
if command -v brave-browser &> /dev/null || [ -d "$HOME/.config/BraveSoftware" ]; then
    install_brave
fi

# Firefox
if command -v firefox &> /dev/null || [ -d "$HOME/.mozilla" ]; then
    install_firefox
fi

# Limpiar archivo temporal
rm -f "$TEMP_MANIFEST"

echo -e "${GREEN}=== Instalación completada ===${NC}"
echo -e "${YELLOW}Próximos pasos:${NC}"
echo -e "1. Instala la extensión desde la carpeta 'extension/'"
echo -e "2. Copia el ID de la extensión y actualiza el manifiesto"
echo -e "3. Ejecuta este script nuevamente para aplicar los cambios"
echo -e ""
echo -e "${GREEN}¡El host nativo está listo para usar!${NC}"
