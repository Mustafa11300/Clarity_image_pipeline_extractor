import os
import logging
import requests
from dotenv import load_dotenv

# Set up clean logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ClarityAPIClient:
    def __init__(self):
        load_dotenv()
        self.auth_token = os.getenv("DASHBOARD_AUTH_TOKEN")
        
        if not self.auth_token:
            raise ValueError("CRITICAL: DASHBOARD_AUTH_TOKEN not found in .env file")
            
        self.headers = {
            "Authorization": f"Bearer {self.auth_token}",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
        self.base_url = "https://services.clarityapp.in/clarity-dashboard"
    
    def fetch_image_url(self, phone_number: str) -> str:
        """Hits the dashboard API to find the user's profile picture URL."""
        endpoint = f"{self.base_url}/newGetListenerWiseDetails"
        
        # --- THE FIX: AGGRESSIVE SANITIZATION ---
        # 1. Remove all '+' symbols, hyphens, and spaces
        clean_number = "".join(filter(str.isdigit, str(phone_number)))
        # 2. Grab ONLY the last 10 digits, and cleanly prepend 91
        formatted_phone = f"91{clean_number[-10:]}"
        
        try:
            response = requests.get(endpoint, headers=self.headers, params={"pn": formatted_phone}, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("sts") == "SUCCESS" and "returnResponse" in data:
                    return data["returnResponse"].get("profilePic")
                else:
                    logging.warning(f"No valid user data found for {formatted_phone}.")
                    return None
            else:
                logging.error(f"API Error {response.status_code} for {formatted_phone}")
                return None
                
        except Exception as e:
            logging.error(f"Network error on {formatted_phone}: {e}")
            return None

    def download_image(self, url: str, phone_number: str) -> str:
        """Downloads the image bytes and saves them locally."""
        output_dir = "input_images"
        os.makedirs(output_dir, exist_ok=True)
        
        filepath = os.path.join(output_dir, f"{phone_number}.webp")
        
        try:
            response = requests.get(url, timeout=15)
            if response.status_code == 200:
                with open(filepath, "wb") as f:
                    f.write(response.content)
                logging.info(f"Successfully downloaded image for {phone_number}")
                return filepath
            else:
                logging.error(f"Failed to download bytes from {url}")
                return None
        except Exception as e:
            logging.error(f"Error saving image for {phone_number}: {e}")
            return None