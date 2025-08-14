#!/bin/bash

# Script de desinstalación del host nativo de YTSage
# Este script elimina el host nativo de Chrome, Chromium, Firefox y Brave

set -e

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${RED}=== Desinstalador del Host Nativo de YTSage ===${NC}"
echo -e "${YELLOW}⚠️  Este script eliminará completamente el host nativo de YTSage${NC}"
echo ""

# Función para desinstalar de un navegador específico
uninstall_from_browser() {
    local browser_name="$1"
    local browser_dir="$2"
    local manifest_path="$browser_dir/com.anxercode.ytsage.json"
    
    if [ -f "$manifest_path" ]; then
        echo -e "${YELLOW}🗑️  Eliminando host nativo de $browser_name...${NC}"
        rm -f "$manifest_path"
        echo -e "${GREEN}✅ Host nativo eliminado de $browser_name${NC}"
        
        # Verificar si el directorio está vacío y eliminarlo si es posible
        if [ -d "$browser_dir" ] && [ -z "$(ls -A "$browser_dir")" ]; then
            echo -e "${BLUE}📁 Directorio vacío eliminado: $browser_dir${NC}"
            rmdir "$browser_dir" 2>/dev/null || echo -e "${YELLOW}⚠️  No se pudo eliminar directorio (puede estar en uso)${NC}"
        fi
    else
        echo -e "${BLUE}ℹ️  Host nativo no encontrado en $browser_name${NC}"
    fi
}

# Función para confirmar desinstalación
confirm_uninstall() {
    echo -e "${YELLOW}¿Estás seguro de que quieres desinstalar el host nativo de YTSage?${NC}"
    echo -e "${YELLOW}Esto eliminará la funcionalidad de integración con el navegador.${NC}"
    echo ""
    echo -e "${BLUE}Navegadores que se desinstalarán:${NC}"
    echo "  • Chrome"
    echo "  • Chromium" 
    echo "  • Firefox"
    echo "  • Brave"
    echo ""
    
    read -p "¿Continuar? (s/N): " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Ss]$ ]]; then
        return 0
    else
        echo -e "${GREEN}Desinstalación cancelada.${NC}"
        exit 0
    fi
}

# Función para mostrar información del sistema
show_system_info() {
    echo -e "${BLUE}=== Información del Sistema ===${NC}"
    echo -e "Sistema operativo: $(lsb_release -d | cut -f2 2>/dev/null || echo 'No disponible')"
    echo -e "Usuario actual: $(whoami)"
    echo -e "Directorio home: $HOME"
    echo ""
}

# Función para verificar navegadores instalados
check_installed_browsers() {
    echo -e "${BLUE}=== Navegadores Detectados ===${NC}"
    
    local browsers=(
        "Chrome:~/.config/google-chrome"
        "Chromium:~/.config/chromium"
        "Firefox:~/.mozilla"
        "Brave:~/.config/BraveSoftware/Brave-Browser"
    )
    
    local found_browsers=()
    
    for browser_info in "${browsers[@]}"; do
        IFS=':' read -r browser_name browser_path <<< "$browser_info"
        browser_path=$(eval echo "$browser_path")
        
        if [ -d "$browser_path" ]; then
            echo -e "✅ $browser_name: $browser_path"
            found_browsers+=("$browser_info")
        else
            echo -e "❌ $browser_name: No encontrado"
        fi
    done
    
    echo ""
    return ${#found_browsers[@]}
}

# Función para desinstalar de todos los navegadores
uninstall_from_all_browsers() {
    echo -e "${BLUE}=== Desinstalando de Todos los Navegadores ===${NC}"
    
    # Chrome
    uninstall_from_browser "Chrome" "$HOME/.config/google-chrome/NativeMessagingHosts"
    
    # Chromium
    uninstall_from_browser "Chromium" "$HOME/.config/chromium/NativeMessagingHosts"
    
    # Firefox
    uninstall_from_browser "Firefox" "$HOME/.mozilla/native-messaging-hosts"
    
    # Brave
    uninstall_from_browser "Brave" "$HOME/.config/BraveSoftware/Brave-Browser/NativeMessagingHosts"
    
    echo ""
}

# Función para limpiar archivos temporales y logs
cleanup_files() {
    echo -e "${BLUE}=== Limpieza de Archivos ===${NC}"
    
    # Limpiar logs
    if [ -f "/tmp/ytsage_native_host.log" ]; then
        echo -e "${YELLOW}🗑️  Eliminando logs del host nativo...${NC}"
        rm -f "/tmp/ytsage_native_host.log"
        echo -e "${GREEN}✅ Logs eliminados${NC}"
    else
        echo -e "${BLUE}ℹ️  No se encontraron logs para eliminar${NC}"
    fi
    
    # Limpiar archivos temporales del instalador
    if [ -f "/tmp/ytsage_host_manifest_temp.json" ]; then
        echo -e "${YELLOW}🗑️  Eliminando archivos temporales...${NC}"
        rm -f "/tmp/ytsage_host_manifest_temp.json"
        echo -e "${GREEN}✅ Archivos temporales eliminados${NC}"
    fi
    
    echo ""
}

# Función para mostrar resumen de la desinstalación
show_uninstall_summary() {
    echo -e "${GREEN}=== Desinstalación Completada ===${NC}"
    echo ""
    echo -e "${YELLOW}📋 Resumen de la desinstalación:${NC}"
    echo "  • Host nativo eliminado de todos los navegadores"
    echo "  • Archivos temporales y logs limpiados"
    echo "  • Configuración de Native Messaging removida"
    echo ""
    echo -e "${BLUE}💡 Para reinstalar en el futuro:${NC}"
    echo "  1. Ejecutar: ./install_host.sh"
    echo "  2. Instalar la extensión en el navegador"
    echo "  3. Actualizar el ID de la extensión en el manifiesto"
    echo ""
    echo -e "${GREEN}¡El host nativo de YTSage ha sido desinstalado completamente!${NC}"
}

# Función principal
main() {
    # Mostrar información del sistema
    show_system_info
    
    # Verificar navegadores instalados
    local browser_count=$(check_installed_browsers)
    
    if [ $browser_count -eq 0 ]; then
        echo -e "${YELLOW}⚠️  No se detectaron navegadores con configuración de Native Messaging${NC}"
        echo -e "${YELLOW}La desinstalación puede no ser necesaria.${NC}"
        echo ""
    fi
    
    # Confirmar desinstalación
    confirm_uninstall
    
    echo -e "${RED}🚀 Iniciando desinstalación...${NC}"
    echo ""
    
    # Desinstalar de todos los navegadores
    uninstall_from_all_browsers
    
    # Limpiar archivos
    cleanup_files
    
    # Mostrar resumen
    show_uninstall_summary
}

# Verificar si se ejecuta con argumentos
if [ "$1" = "--force" ]; then
    echo -e "${YELLOW}⚠️  Modo forzado activado - saltando confirmación${NC}"
    echo ""
    # Saltar confirmación en modo forzado
    show_system_info
    check_installed_browsers
    echo -e "${RED}🚀 Iniciando desinstalación...${NC}"
    echo ""
    uninstall_from_all_browsers
    cleanup_files
    show_uninstall_summary
elif [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    echo -e "${BLUE}Uso: $0 [OPCIÓN]${NC}"
    echo ""
    echo "Opciones:"
    echo "  --force    Desinstalar sin confirmación"
    echo "  --help     Mostrar esta ayuda"
    echo "  -h         Mostrar esta ayuda"
    echo ""
    echo "Ejemplos:"
    echo "  $0              # Desinstalación interactiva"
    echo "  $0 --force      # Desinstalación automática"
    echo "  $0 --help       # Mostrar ayuda"
    exit 0
else
    # Ejecutar desinstalación normal
    main
fi
