"""
Servidor de sockets para YTSage
Maneja la comunicación con el host nativo del navegador.
"""

import socket
import json
import threading
import logging
from PySide6.QtCore import QObject, Signal

logger = logging.getLogger(__name__)


class YTSageSocketServer(QObject):
    """Servidor de sockets que escucha URLs del host nativo."""
    
    # Señal emitida cuando se recibe una URL
    url_received = Signal(str)
    
    def __init__(self, host='localhost', port=60001):
        super().__init__()
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False
        self.server_thread = None
        
    def start_server(self):
        """Inicia el servidor en un hilo separado."""
        if self.running:
            logger.warning("Servidor ya está ejecutándose")
            return
            
        self.running = True
        self.server_thread = threading.Thread(target=self._run_server, daemon=True)
        self.server_thread.start()
        logger.info(f"Servidor iniciado en {self.host}:{self.port}")
        
    def stop_server(self):
        """Detiene el servidor."""
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception as e:
                logger.error(f"Error cerrando servidor: {e}")
        logger.info("Servidor detenido")
        
    def _run_server(self):
        """Ejecuta el servidor en el hilo."""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(1)
            
            logger.info(f"Escuchando conexiones en {self.host}:{self.port}")
            
            while self.running:
                try:
                    # Aceptar conexión con timeout para poder verificar si se debe detener
                    self.server_socket.settimeout(1.0)
                    client_socket, address = self.server_socket.accept()
                    logger.info(f"Conexión aceptada desde {address}")
                    
                    # Manejar la conexión en un hilo separado
                    client_thread = threading.Thread(
                        target=self._handle_client, 
                        args=(client_socket, address),
                        daemon=True
                    )
                    client_thread.start()
                    
                except socket.timeout:
                    # Timeout normal, continuar el bucle
                    continue
                except Exception as e:
                    if self.running:
                        logger.error(f"Error aceptando conexión: {e}")
                        
        except Exception as e:
            logger.error(f"Error iniciando servidor: {e}")
        finally:
            if self.server_socket:
                try:
                    self.server_socket.close()
                except Exception as e:
                    logger.error(f"Error cerrando socket del servidor: {e}")
                    
    def _handle_client(self, client_socket, address):
        """Maneja una conexión de cliente."""
        try:
            # Recibir datos del cliente
            data = client_socket.recv(1024)
            if not data:
                return
                
            # Decodificar el mensaje JSON
            try:
                message = json.loads(data.decode('utf-8'))
                url = message.get('url')
                
                if url:
                    logger.info(f"URL recibida desde {address}: {url}")
                    # Emitir señal con la URL
                    self.url_received.emit(url)
                    
                    # Enviar confirmación al cliente
                    response = {"status": "success", "message": "URL received"}
                    client_socket.send(json.dumps(response).encode('utf-8'))
                else:
                    logger.warning(f"Mensaje sin URL recibido desde {address}")
                    response = {"status": "error", "message": "No URL provided"}
                    client_socket.send(json.dumps(response).encode('utf-8'))
                    
            except json.JSONDecodeError as e:
                logger.error(f"Error decodificando JSON desde {address}: {e}")
                response = {"status": "error", "message": "Invalid JSON"}
                client_socket.send(json.dumps(response).encode('utf-8'))
                
        except Exception as e:
            logger.error(f"Error manejando cliente {address}: {e}")
        finally:
            try:
                client_socket.close()
            except Exception as e:
                logger.error(f"Error cerrando socket del cliente: {e}")
