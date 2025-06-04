"""
Keep-alive service to prevent Render app from going inactive.
This script pings the app periodically to keep it awake.
"""

import requests
import time
import os
import logging
from threading import Thread

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class KeepAlive:
    def __init__(self, app_url=None, ping_interval=840):  # 14 minutes
        """
        Initialize keep-alive service
        
        Args:
            app_url: URL of your Render app (auto-detected if None)
            ping_interval: Seconds between pings (default 14 minutes)
        """
        self.app_url = app_url or self._get_app_url()
        self.ping_interval = ping_interval
        self.running = False
        
    def _get_app_url(self):
        """Auto-detect the app URL from environment variables"""
        # Render sets RENDER_EXTERNAL_URL automatically
        return os.environ.get('RENDER_EXTERNAL_URL', 'http://localhost:5000')
    
    def ping(self):
        """Send a ping request to keep the app alive"""
        try:
            response = requests.get(self.app_url, timeout=30)
            if response.status_code == 200:
                logger.info(f"✅ Keep-alive ping successful - Status: {response.status_code}")
            else:
                logger.warning(f"⚠️ Ping returned status: {response.status_code}")
        except Exception as e:
            logger.error(f"❌ Keep-alive ping failed: {str(e)}")
    
    def start(self):
        """Start the keep-alive service in a background thread"""
        if not self.running:
            self.running = True
            thread = Thread(target=self._run_service, daemon=True)
            thread.start()
            logger.info(f"🚀 Keep-alive service started - Pinging {self.app_url} every {self.ping_interval//60} minutes")
    
    def _run_service(self):
        """Run the keep-alive service loop"""
        while self.running:
            time.sleep(self.ping_interval)
            self.ping()
    
    def stop(self):
        """Stop the keep-alive service"""
        self.running = False
        logger.info("⏹️ Keep-alive service stopped")

# Global keep-alive instance
keep_alive_service = KeepAlive()

def start_keep_alive():
    """Start the keep-alive service"""
    keep_alive_service.start()

def stop_keep_alive():
    """Stop the keep-alive service"""
    keep_alive_service.stop()