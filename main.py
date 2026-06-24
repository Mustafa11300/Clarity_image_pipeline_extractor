import logging
import time
from extractor import ClarityAPIClient
from sheets import GoogleSheetManager

def run_bulk_extraction():
    logging.info("Initializing Bulk Extraction Pipeline...")
    
    # 1. Spin up the workers
    sheet_manager = GoogleSheetManager()
    api_client = ClarityAPIClient()
    
    # I pulled this exact tab name from your earlier screenshots
    tab_name = "List - 24062026" 
    
    # 2. Fetch the data
    logging.info(f"Reading phone numbers from tab: {tab_name}...")
    phone_numbers = sheet_manager.get_phone_numbers(tab_name)
    logging.info(f"Found {len(phone_numbers)} valid phone numbers to process.")
    
    success_count = 0
    fail_count = 0

    # 3. The Main Processing Loop
    for index, phone in enumerate(phone_numbers, start=1):
        logging.info(f"[{index}/{len(phone_numbers)}] Processing: {phone}")
        
        # Extract
        image_url = api_client.fetch_image_url(phone)
        
        # Download
        if image_url:
            saved_path = api_client.download_image(image_url, phone)
            if saved_path:
                success_count += 1
            else:
                fail_count += 1
        else:
            fail_count += 1
            
        # RATE LIMITING: Pause for 1 second to avoid overloading your backend
        time.sleep(1)

    # 4. End of Run Report
    logging.info("=== PIPELINE RUN COMPLETE ===")
    logging.info(f"Total Processed: {len(phone_numbers)}")
    logging.info(f"Successfully Downloaded: {success_count}")
    logging.info(f"Failed: {fail_count}")

if __name__ == "__main__":
    run_bulk_extraction()