#!/usr/bin/env python3
"""
YTSage Native Messaging Host
Script intermediario que recibe mensajes del navegador y los envía a la 
aplicación principal de YTSage.
"""

import sys
import json
import struct
import socket
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/ytsage_native_host.log'),
        logging.StreamHandler(sys.stderr)
    ]
)

logger = logging.getLogger(__name__)


class YTSageNativeHost:
    def __init__(self):
        self.host = 'localhost'
        self.port = 60001
        self.socket = None
        
    def read_message(self):
        """Lee un mensaje del navegador desde stdin."""
        try:
            # Leer los primeros 4 bytes (longitud del mensaje)
            raw_length = sys.stdin.buffer.read(4)
            if not raw_length:
                return None
                
            # Decodificar la longitud del mensaje
            message_length = struct.unpack('@I', raw_length)[0]
            
            # Leer el mensaje completo
            message = sys.stdin.buffer.read(message_length)
            if not message:
                return None
                
            # Decodificar el mensaje JSON
            return json.loads(message.decode('utf-8'))
            
        except Exception as e:
            logger.error(f"Error leyendo mensaje: {e}")
            return None
    
    def send_response(self, response):
        """Envía una respuesta al navegador."""
        try:
            # Codificar la respuesta como JSON
            response_json = json.dumps(response)
            response_bytes = response_json.encode('utf-8')
            
            # Enviar la longitud seguida del mensaje
            sys.stdout.buffer.write(struct.pack('@I', len(response_bytes)))
            sys.stdout.buffer.write(response_bytes)
            sys.stdout.buffer.flush()
            
        except Exception as e:
            logger.error(f"Error enviando respuesta: {e}")
    
    def connect_to_ytsage(self):
        """Conecta al servidor de YTSage."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            logger.info(f"Conectado a YTSage en {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.error(f"Error conectando a YTSage: {e}")
            return False
    
    def send_url_to_ytsage(self, url):
        """Envía una URL a la aplicación YTSage."""
        try:
            if not self.socket:
                if not self.connect_to_ytsage():
                    return False
            
            # Enviar la URL como JSON
            message = json.dumps({"url": url})
            self.socket.send(message.encode('utf-8'))
            
            # Esperar confirmación
            response = self.socket.recv(1024).decode('utf-8')
            logger.info(f"Respuesta de YTSage: {response}")
            return True
            
        except Exception as e:
            logger.error(f"Error enviando URL a YTSage: {e}")
            # Intentar reconectar
            self.socket = None
            return False
    
    def run(self):
        """Bucle principal del host."""
        logger.info("Iniciando YTSage Native Host")
        
        while True:
            try:
                # Leer mensaje del navegador
                message = self.read_message()
                if not message:
                    logger.warning("No se pudo leer mensaje del navegador")
                    break
                
                logger.info(f"Mensaje recibido: {message}")
                
                # Extraer URL del mensaje
                url = message.get('url')
                if not url:
                    logger.error("No se encontró URL en el mensaje")
                    self.send_response({"success": False, "error": "No URL provided"})
                    continue
                
                # Enviar URL a YTSage
                if self.send_url_to_ytsage(url):
                    self.send_response({
                        "success": True, 
                        "message": "URL sent to YTSage"
                    })
                    logger.info(f"URL enviada exitosamente: {url}")
                else:
                    self.send_response({
                        "success": False, 
                        "error": "Failed to send URL to YTSage"
                    })
                    logger.error("Error enviando URL a YTSage")
                    
            except KeyboardInterrupt:
                logger.info("Interrumpido por el usuario")
                break
            except Exception as e:
                logger.error(f"Error inesperado: {e}")
                self.send_response({"success": False, "error": str(e)})
        
        # Limpiar conexión
        if self.socket:
            self.socket.close()
        logger.info("YTSage Native Host terminado")


if __name__ == '__main__':
    host = YTSageNativeHost()
    host.run()
