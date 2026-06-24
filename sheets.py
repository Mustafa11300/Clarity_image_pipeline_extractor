import os
import logging
import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

class GoogleSheetManager:
    def __init__(self):
        load_dotenv()
        self.sheet_id = os.getenv("GOOGLE_SHEET_ID")
        
        if not self.sheet_id:
            raise ValueError("CRITICAL: GOOGLE_SHEET_ID not found in .env file")
            
        scopes = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
        
        try:
            creds = Credentials.from_service_account_file("credentials.json", scopes=scopes)
            self.client = gspread.authorize(creds)
            logging.info("Successfully authenticated with Google Sheets.")
        except Exception as e:
            raise Exception(f"Failed to authenticate with Google Sheets: {e}")

    def get_phone_numbers(self, tab_name: str) -> list:
        """Pulls all phone numbers from column A, skipping the header."""
        try:
            workbook = self.client.open_by_key(self.sheet_id)
            sheet = workbook.worksheet(tab_name)
            
            # Extract Column A. col_values(1)[1:] skips the first row (header)
            numbers = sheet.col_values(1)[1:]
            
            # Clean the data: remove empty rows and strip accidental spaces
            cleaned_numbers = [str(num).strip() for num in numbers if str(num).strip()]
            return cleaned_numbers
            
        except Exception as e:
            logging.error(f"Failed to read data from tab '{tab_name}': {e}")
            return []