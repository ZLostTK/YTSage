document.addEventListener('DOMContentLoaded', function() {
    const sendButton = document.getElementById('send-button');
    const statusDiv = document.getElementById('status');
    
    function showStatus(message, type) {
        statusDiv.textContent = message;
        statusDiv.className = `status ${type}`;
        statusDiv.style.display = 'block';
        
        // Ocultar el mensaje después de 3 segundos
        setTimeout(() => {
            statusDiv.style.display = 'none';
        }, 3000);
    }
    
    function isYouTubeUrl(url) {
        return url.includes('youtube.com') || url.includes('youtu.be');
    }
    
    sendButton.addEventListener('click', function() {
        // Obtener la pestaña activa
        chrome.tabs.query({active: true, currentWindow: true}, function(tabs) {
            if (tabs.length === 0) {
                showStatus('No se pudo obtener la pestaña actual', 'error');
                return;
            }
            
            const currentTab = tabs[0];
            const url = currentTab.url;
            
            // Verificar si es una URL de YouTube
            if (!isYouTubeUrl(url)) {
                showStatus('Esta página no es de YouTube', 'error');
                return;
            }
            
            // Conectar al host nativo
            try {
                const port = chrome.runtime.connectNative('com.anxercode.ytsage');
                
                // Enviar la URL
                port.postMessage({url: url});
                
                // Manejar la respuesta
                port.onMessage.addListener(function(response) {
                    if (response.success) {
                        showStatus('URL enviada a YTSage', 'success');
                        // Cerrar el popup después de un breve delay
                        setTimeout(() => {
                            window.close();
                        }, 1500);
                    } else {
                        showStatus('Error: ' + (response.error || 'Error desconocido'), 'error');
                    }
                    port.disconnect();
                });
                
                // Manejar errores de conexión
                port.onDisconnect.addListener(function() {
                    if (chrome.runtime.lastError) {
                        showStatus('Error de conexión: ' + chrome.runtime.lastError.message, 'error');
                    }
                });
                
            } catch (error) {
                showStatus('Error conectando con YTSage: ' + error.message, 'error');
            }
        });
    });
});
