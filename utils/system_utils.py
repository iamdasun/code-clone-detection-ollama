import subprocess
import shutil
import os
from colorama import Fore

def log_system(msg, color=Fore.CYAN):
    print(f"{color}[SYSTEM] {msg}{Fore.RESET}")

def check_and_install_dependencies():
    """
    Checks for required compilers and installs them if missing (Ubuntu/Debian).
    """
    dependencies = {
        "javac": "default-jdk",
        "gcc": "gcc",
        "g++": "g++",
        "python3": "python3"
    }
    
    missing = []
    for cmd, package in dependencies.items():
        if shutil.which(cmd) is None:
            missing.append(package)
            log_system(f"Missing dependency: {cmd} (Package: {package})", Fore.YELLOW)
        else:
            log_system(f"Dependency found: {cmd}", Fore.GREEN)
            
    if not missing:
        log_system("All system dependencies are met.", Fore.GREEN)
        return

    log_system(f"Attempting to install missing packages: {', '.join(missing)}...", Fore.CYAN)
    
    try:
        # Check if we have sudo or are root
        is_root = os.getuid() == 0
        prefix = [] if is_root else ["sudo"]
        
        log_system("Updating package list...", Fore.CYAN)
        subprocess.run(prefix + ["apt-get", "update"], check=True)
        
        log_system(f"Installing {', '.join(missing)}...", Fore.CYAN)
        subprocess.run(prefix + ["apt-get", "install", "-y"] + missing, check=True)
        
        log_system("Dependencies installed successfully.", Fore.GREEN)
    except Exception as e:
        log_system(f"Failed to install dependencies: {e}", Fore.RED)
        log_system("Please install them manually: " + " ".join(missing), Fore.YELLOW)

if __name__ == "__main__":
    check_and_install_dependencies()
