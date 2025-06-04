"""
External ping service to keep Render app alive.
This can be deployed as a separate service or used locally.
"""

import requests
import time
import schedule
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ExternalPingService:
    def __init__(self, app_url, ping_interval_minutes=14):
        """
        Initialize external ping service
        
        Args:
            app_url: URL of your Render app
            ping_interval_minutes: Minutes between pings (default 14)
        """
        self.app_url = app_url
        self.ping_interval = ping_interval_minutes
        
    def ping_app(self):
        """Send a ping request to keep the app alive"""
        try:
            response = requests.get(self.app_url, timeout=30)
            if response.status_code == 200:
                logger.info(f"✅ Ping successful - {self.app_url} - Status: {response.status_code}")
            else:
                logger.warning(f"⚠️ Ping returned status: {response.status_code}")
        except Exception as e:
            logger.error(f"❌ Ping failed: {str(e)}")
    
    def start_service(self):
        """Start the ping service with scheduled intervals"""
        logger.info(f"🚀 Starting ping service for {self.app_url}")
        logger.info(f"⏰ Pinging every {self.ping_interval} minutes")
        
        # Schedule the ping job
        schedule.every(self.ping_interval).minutes.do(self.ping_app)
        
        # Run the first ping immediately
        self.ping_app()
        
        # Keep the service running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

if __name__ == "__main__":
    # Replace with your actual Render app URL
    APP_URL = "https://your-app-name.onrender.com"
    
    # Create and start the ping service
    ping_service = ExternalPingService(APP_URL)
    ping_service.start_service()