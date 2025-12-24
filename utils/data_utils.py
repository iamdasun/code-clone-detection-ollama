import gdown
import os
from colorama import Fore

def log_data(msg, color=Fore.CYAN):
    print(f"{color}[DATA] {msg}{Fore.RESET}")

def download_from_gdrive(url, output_path):
    """
    Downloads a file from Google Drive.
    """
    if not url:
        log_data("No GDrive URL provided for download.", Fore.RED)
        return False

    log_data(f"Attempting to download dataset from: {url}", Fore.CYAN)
    try:
        # gdown handles the extraction of the file ID automatically from the URL
        gdown.download(url, output_path, quiet=False, fuzzy=True)
        
        if os.path.exists(output_path):
            log_data(f"Successfully downloaded dataset to {output_path}", Fore.GREEN)
            return True
        else:
            log_data("Download failed: File not found after download attempt.", Fore.RED)
            return False
    except Exception as e:
        log_data(f"Critical error during GDrive download: {e}", Fore.RED)
        return False
