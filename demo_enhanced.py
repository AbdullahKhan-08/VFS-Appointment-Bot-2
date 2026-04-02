#!/usr/bin/env python3
"""
VFS Enhanced Bot - Demonstration Script
Shows all the new features for Angola -> Brazil/Portugal routes
"""

import sys
import os
sys.path.append('.')

from vfs_appointment_bot.utils.profile_manager import ProfileManager, ApplicantProfile
from vfs_appointment_bot.utils.captcha_handler import CaptchaManager
from vfs_appointment_bot.utils.proxy_manager import ProxyManager, DEFAULT_PROXIES
from vfs_appointment_bot.utils.vfs_logger import VFSLogger, EventType, LogLevel
from vfs_appointment_bot.vfs_bot.vfs_bot_factory import get_vfs_bot

def demonstrate_profile_management():
    """Demonstrate profile management system"""
    print("\n[PROFILE MANAGEMENT DEMO]")
    print("=" * 40)
    
    pm = ProfileManager("profiles.json")
    
    # Show existing profiles
    profiles = pm.get_all_profiles()
    print(f"Loaded {len(profiles)} profiles:")
    
    for profile in profiles:
        print(f"  - {profile.full_name} ({profile.priority} priority)")
        print(f"    Passport: {profile.passport_number}")
        print(f"    Email: {profile.email}")
        print()
    
    # Show high priority profiles
    high_priority = pm.get_high_priority_profiles()
    print(f"High Priority Profiles: {len(high_priority)}")
    
    # Export profiles
    csv_export = pm.export_profiles("csv")
    print(f"CSV Export preview (first 200 chars):")
    print(csv_export[:200] + "...")
    print()

def demonstrate_captcha_handling():
    """Demonstrate captcha handling system"""
    print("[CAPTCHA HANDLING DEMO]")
    print("=" * 40)
    
    config = {
        "captcha_strategy": "manual",
        "captcha_api_key": "demo-key",
        "captcha_service": "2captcha",
        "captcha_max_retries": 3
    }
    
    captcha_manager = CaptchaManager(config)
    print("Captcha manager initialized")
    print(f"Strategy: {config['captcha_strategy']}")
    print(f"Service: {config['captcha_service']}")
    print(f"Max Retries: {config['captcha_max_retries']}")
    print()

def demonstrate_proxy_management():
    """Demonstrate proxy management system"""
    print("[PROXY MANAGEMENT DEMO]")
    print("=" * 40)
    
    proxy_manager = ProxyManager(DEFAULT_PROXIES)
    
    print("Available Proxies:")
    for i, proxy in enumerate(DEFAULT_PROXIES, 1):
        print(f"  {i}. {proxy.host}:{proxy.port} ({proxy.country} - {proxy.type})")
    
    current_proxy = proxy_manager.get_current_proxy()
    if current_proxy:
        print(f"\nCurrent Proxy: {current_proxy.host}:{current_proxy.port}")
    
    stats = proxy_manager.get_session_stats()
    print(f"Session Stats: {stats}")
    print()

def demonstrate_logging_system():
    """Demonstrate logging system"""
    print("[LOGGING SYSTEM DEMO]")
    print("=" * 40)
    
    logger = VFSLogger("demo_logs")
    
    # Simulate some events
    logger.log_event(
        EventType.SYSTEM_START,
        "AO", "BR",
        "Demo system started",
        level=LogLevel.INFO
    )
    
    logger.log_event(
        EventType.SLOT_DETECTED,
        "AO", "BR", 
        "Found 3 available slots",
        details={"slots": ["2024-02-15", "2024-02-16", "2024-02-17"]},
        level=LogLevel.INFO
    )
    
    logger.log_event(
        EventType.BOOKING_ATTEMPT,
        "AO", "BR",
        "Attempting booking for profile_001",
        profile_id="profile_001",
        level=LogLevel.INFO
    )
    
    # Show session report
    report = logger.get_session_report()
    print(f"Session Report:")
    print(f"  Duration: {report['duration_minutes']:.2f} minutes")
    print(f"  Success Rate: {report['success_rate']:.1f}%")
    print(f"  Statistics: {report['statistics']}")
    print()

def demonstrate_country_bots():
    """Demonstrate country-specific bots"""
    print("[COUNTRY-SPECIFIC BOTS DEMO]")
    print("=" * 40)
    
    try:
        # Test Brazil bot
        br_bot = get_vfs_bot("AO", "BR")
        print(f"Brazil Bot: {type(br_bot).__name__}")
        print(f"   Source: {br_bot.source_country_code}")
        print(f"   Destination: {br_bot.destination_country_code}")
        print(f"   Parameters: {br_bot.appointment_param_keys}")
        
        # Test Portugal bot
        pt_bot = get_vfs_bot("AO", "PT")
        print(f"Portugal Bot: {type(pt_bot).__name__}")
        print(f"   Source: {pt_bot.source_country_code}")
        print(f"   Destination: {pt_bot.destination_country_code}")
        print(f"   Parameters: {pt_bot.appointment_param_keys}")
        
    except Exception as e:
        print(f"Bot creation error: {e}")
    
    print()

def demonstrate_enhanced_features():
    """Demonstrate all enhanced features"""
    print("VFS Enhanced Bot - Feature Demonstration")
    print("=" * 60)
    print("Comprehensive system for Angola -> Brazil/Portugal visa appointments")
    print()
    
    demonstrate_profile_management()
    demonstrate_captcha_handling()
    demonstrate_proxy_management()
    demonstrate_logging_system()
    demonstrate_country_bots()
    
    print("[DEMONSTRATION COMPLETE]")
    print("=" * 60)
    print("\nSystem Features Summary:")
    print("✓ Multi-profile management with priority levels")
    print("✓ Advanced captcha handling (manual + service integration)")
    print("✓ Proxy rotation and IP management")
    print("✓ Comprehensive logging and reporting")
    print("✓ Country-specific bots for Brazil and Portugal")
    print("✓ Real-time monitoring and notifications")
    print("✓ Web dashboard with React frontend")
    print("✓ Excel import/export for profiles")
    print("✓ Session management and anti-detection")
    print()
    
    print("Ready for Angola -> Brazil/Portugal visa automation!")
    print("\nTo start monitoring:")
    print("   python vfs_appointment_bot/enhanced_main.py -sc AO -dc BR --continuous")
    print("   python vfs_appointment_bot/enhanced_main.py -sc AO -dc PT --continuous")
    print("\nTo access dashboard:")
    print("   python dashboard/api_server.py")
    print("   cd dashboard && npm start")

if __name__ == "__main__":
    demonstrate_enhanced_features()