#!/usr/bin/env python3
"""
VFS Enhanced Bot Setup Script
Comprehensive setup for Angola → Brazil/Portugal visa appointment automation
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def check_python_version():
    """Check if Python version is compatible"""
    print_header("Checking Python Version")
    
    if sys.version_info < (3, 9):
        print("❌ Python 3.9+ is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")

def install_dependencies():
    """Install required Python packages"""
    print_header("Installing Dependencies")
    
    dependencies = [
        "playwright>=1.43.0",
        "playwright-stealth>=1.0.6",
        "twilio>=9.0.4",
        "tqdm>=4.66.2",
        "flask>=2.0.0",
        "flask-cors>=3.0.0",
        "requests>=2.28.0",
        "pandas>=1.5.0",
        "openpyxl>=3.0.0"
    ]
    
    for dep in dependencies:
        print(f"Installing {dep}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            print(f"✅ {dep} installed successfully")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {dep}")
            return False
    
    return True

def install_playwright_browsers():
    """Install Playwright browsers"""
    print_header("Installing Playwright Browsers")
    
    try:
        subprocess.check_call([sys.executable, "-m", "playwright", "install"])
        print("✅ Playwright browsers installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install Playwright browsers")
        return False

def create_directories():
    """Create necessary directories"""
    print_header("Creating Directory Structure")
    
    directories = [
        "logs",
        "profiles",
        "exports",
        "dashboard/build",
        "dashboard/src/components",
        "dashboard/public"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def setup_configuration():
    """Setup configuration files"""
    print_header("Setting Up Configuration")
    
    # Check if config already exists
    config_path = Path("config/config.ini")
    if config_path.exists():
        print("⚠️  Configuration file already exists. Skipping setup.")
        return
    
    # Configuration will be created from existing template
    print("✅ Configuration setup complete")

def create_sample_profiles():
    """Create sample applicant profiles"""
    print_header("Creating Sample Profiles")
    
    sample_profiles = {
        "angolan_applicant_001": {
            "profile_id": "angolan_applicant_001",
            "full_name": "João Manuel Silva",
            "passport_number": "AO123456789",
            "date_of_birth": "1990-05-15",
            "passport_expiry": "2028-03-20",
            "nationality": "Angolan",
            "email": "joao.silva@example.com",
            "phone": "+244923456789",
            "priority": "high"
        },
        "angolan_applicant_002": {
            "profile_id": "angolan_applicant_002",
            "full_name": "Maria Fernandes Costa",
            "passport_number": "AO987654321",
            "date_of_birth": "1985-08-22",
            "passport_expiry": "2027-11-10",
            "nationality": "Angolan",
            "email": "maria.costa@example.com",
            "phone": "+244912345678",
            "priority": "high"
        }
    }
    
    with open("profiles.json", "w") as f:
        json.dump(sample_profiles, f, indent=2)
    
    print("✅ Sample profiles created")

def setup_dashboard():
    """Setup React dashboard"""
    print_header("Setting Up Dashboard")
    
    # Check if Node.js is available
    try:
        subprocess.check_call(["node", "--version"], stdout=subprocess.DEVNULL)
        print("✅ Node.js detected")
        
        # Install dashboard dependencies
        if Path("dashboard/package.json").exists():
            os.chdir("dashboard")
            print("Installing dashboard dependencies...")
            subprocess.check_call(["npm", "install"])
            os.chdir("..")
            print("✅ Dashboard dependencies installed")
        else:
            print("⚠️  Dashboard package.json not found. Dashboard setup skipped.")
            
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  Node.js not found. Dashboard will not be available.")
        print("   Install Node.js from https://nodejs.org/ to enable dashboard features.")

def create_startup_script():
    """Create startup script"""
    print_header("Creating Startup Scripts")
    
    # Windows batch file
    windows_script = """@echo off
echo Starting VFS Enhanced Bot System...
echo.

:: Start API Server
echo Starting API Server...
start cmd /k "cd dashboard && python api_server.py"
timeout /t 5

:: Start Bot Monitor
echo Starting Bot Monitor...
start cmd /k "python vfs_appointment_bot/enhanced_main.py -sc AO -dc BR --continuous"

echo.
echo VFS Enhanced Bot System started!
echo.
echo Dashboard: http://localhost:5000
echo Logs: Check logs/ directory
echo.
echo Press any key to stop all services...
pause
"""
    
    # Unix shell script
    unix_script = """#!/bin/bash
echo "Starting VFS Enhanced Bot System..."
echo

# Start API Server
echo "Starting API Server..."
cd dashboard && python3 api_server.py &
API_PID=$!
sleep 5

# Start Bot Monitor
echo "Starting Bot Monitor..."
cd ..
python3 vfs_appointment_bot/enhanced_main.py -sc AO -dc BR --continuous &
BOT_PID=$!

echo
echo "VFS Enhanced Bot System started!"
echo
echo "Dashboard: http://localhost:5000"
echo "Logs: Check logs/ directory"
echo
echo "Press Ctrl+C to stop all services..."

# Wait for interrupt
trap "kill $API_PID $BOT_PID; exit" INT
wait
"""
    
    # Write scripts
    with open("start_windows.bat", "w") as f:
        f.write(windows_script)
    
    with open("start_unix.sh", "w") as f:
        f.write(unix_script)
    
    # Make Unix script executable
    if os.name != 'nt':
        os.chmod("start_unix.sh", 0o755)
    
    print("✅ Startup scripts created")

def print_final_instructions():
    """Print final setup instructions"""
    print_header("Setup Complete! 🎉")
    
    print("""
🚀 VFS Enhanced Bot System is ready to use!

📋 Next Steps:
1. Update configuration in config/config.ini with your credentials
2. Add your proxy configurations in config/config.ini
3. Update applicant profiles in profiles.json
4. Configure notification settings (email, Telegram, etc.)

🎯 To Start Monitoring:
""")
    
    if os.name == 'nt':
        print("   Windows: run 'start_windows.bat'")
    else:
        print("   Linux/Mac: run './start_unix.sh'")
    
    print("""
📊 Dashboard Access:
   Open your browser to: http://localhost:5000

🌍 Supported Routes:
   • Angola (AO) → Brazil (BR)
   • Angola (AO) → Portugal (PT)

🔧 Key Features:
   ✓ Multi-profile management
   ✓ Advanced captcha handling
   ✓ Proxy rotation & IP management
   ✓ Real-time notifications
   ✓ Comprehensive logging
   ✓ Web dashboard
   ✓ Excel import/export

📞 For Support:
   Check logs/ directory for detailed logs
   Contact: support@vfsbot.com
""")

def main():
    """Main setup function"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║         VFS Enhanced Bot - Angola → Brazil/Portugal          ║
║                                                              ║
║         Automated Visa Appointment System                    ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    try:
        check_python_version()
        
        if not install_dependencies():
            print("❌ Dependency installation failed")
            sys.exit(1)
        
        if not install_playwright_browsers():
            print("❌ Browser installation failed")
            sys.exit(1)
        
        create_directories()
        setup_configuration()
        create_sample_profiles()
        setup_dashboard()
        create_startup_script()
        
        print_final_instructions()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()