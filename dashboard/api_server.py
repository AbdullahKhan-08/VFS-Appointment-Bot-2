from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import json
import os
import threading
import time
from datetime import datetime
from typing import Dict, List

# Import our VFS bot components
import sys
sys.path.append('..')
from vfs_appointment_bot.utils.profile_manager import ProfileManager
from vfs_appointment_bot.utils.vfs_logger import VFSLogger, EventType, LogLevel
from vfs_appointment_bot.enhanced_main import EnhancedVFSBot

app = Flask(__name__)
CORS(app)

# Global state
bot_instance = None
bot_thread = None
bot_status = "stopped"
session_stats = {
    "slotsDetected": 0,
    "bookingAttempts": 0,
    "bookingSuccesses": 0,
    "successRate": 0,
    "uptime": "0h 0m",
    "startTime": None
}

# Initialize components
profile_manager = ProfileManager("../profiles.json")
logger = VFSLogger("../logs")


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current bot status"""
    return jsonify({
        "status": bot_status,
        "timestamp": datetime.now().isoformat(),
        "uptime": calculate_uptime()
    })


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get session statistics"""
    update_session_stats()
    return jsonify(session_stats)


@app.route('/api/start', methods=['POST'])
def start_bot():
    """Start the VFS bot"""
    global bot_instance, bot_thread, bot_status, session_stats
    
    try:
        data = request.get_json() or {}
        source_country = data.get('source_country', 'AO')
        destination_country = data.get('destination_country', 'BR')
        
        if bot_status == "running":
            return jsonify({"error": "Bot is already running"}), 400
        
        # Initialize bot
        bot_instance = EnhancedVFSBot()
        
        # Create arguments object
        class Args:
            def __init__(self):
                self.source_country_code = source_country
                self.destination_country_code = destination_country
                self.appointment_params = data.get('appointment_params', {})
                self.continuous = True
        
        args = Args()
        
        if bot_instance.initialize(args):
            bot_status = "running"
            session_stats["startTime"] = datetime.now()
            
            # Start bot in background thread
            bot_thread = threading.Thread(
                target=run_bot_background,
                args=(bot_instance, args),
                daemon=True
            )
            bot_thread.start()
            
            logger.log_event(
                EventType.SYSTEM_START,
                source_country,
                destination_country,
                "VFS Bot started via dashboard",
                level=LogLevel.INFO
            )
            
            return jsonify({
                "status": "started",
                "message": f"VFS Bot started for {source_country} → {destination_country}"
            })
        else:
            return jsonify({"error": "Failed to initialize bot"}), 500
            
    except Exception as e:
        logger.log_event(
            EventType.SYSTEM_ERROR,
            "AO",
            "BR",
            f"Failed to start bot: {str(e)}",
            level=LogLevel.ERROR
        )
        return jsonify({"error": str(e)}), 500


@app.route('/api/stop', methods=['POST'])
def stop_bot():
    """Stop the VFS bot"""
    global bot_status, bot_instance
    
    try:
        if bot_status != "running":
            return jsonify({"error": "Bot is not running"}), 400
        
        bot_status = "stopped"
        
        logger.log_event(
            EventType.SYSTEM_STOP,
            "AO",
            "BR",
            "VFS Bot stopped via dashboard",
            level=LogLevel.INFO
        )
        
        return jsonify({
            "status": "stopped",
            "message": "VFS Bot stopped successfully"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/profiles', methods=['GET'])
def get_profiles():
    """Get all profiles"""
    try:
        profiles = profile_manager.get_all_profiles()
        profiles_data = [
            {
                "profile_id": p.profile_id,
                "full_name": p.full_name,
                "passport_number": p.passport_number,
                "nationality": p.nationality,
                "priority": p.priority,
                "email": p.email,
                "phone": p.phone
            }
            for p in profiles
        ]
        
        return jsonify({
            "profiles": profiles_data,
            "total": len(profiles_data)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/profiles', methods=['POST'])
def create_profile():
    """Create a new profile"""
    try:
        data = request.get_json()
        
        # Create profile from data
        from vfs_appointment_bot.utils.profile_manager import ApplicantProfile
        profile = ApplicantProfile(
            profile_id=data.get('profile_id', f"profile_{int(time.time())}"),
            full_name=data['full_name'],
            passport_number=data['passport_number'],
            date_of_birth=data['date_of_birth'],
            passport_expiry=data['passport_expiry'],
            nationality=data.get('nationality', 'Angolan'),
            email=data['email'],
            phone=data['phone'],
            priority=data.get('priority', 'normal')
        )
        
        success = profile_manager.add_profile(profile)
        
        if success:
            return jsonify({
                "message": "Profile created successfully",
                "profile_id": profile.profile_id
            })
        else:
            return jsonify({"error": "Failed to create profile"}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/profiles/<profile_id>', methods=['DELETE'])
def delete_profile(profile_id):
    """Delete a profile"""
    try:
        success = profile_manager.delete_profile(profile_id)
        
        if success:
            return jsonify({"message": "Profile deleted successfully"})
        else:
            return jsonify({"error": "Profile not found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get recent logs"""
    try:
        limit = request.args.get('limit', 100, type=int)
        level = request.args.get('level', None)
        
        # Get logs from logger
        logs = logger.daily_logs[-limit:]  # Get last N logs
        
        if level:
            logs = [log for log in logs if log.level == level.upper()]
        
        logs_data = [
            {
                "timestamp": log.timestamp,
                "level": log.level,
                "event_type": log.event_type,
                "message": log.message,
                "source_country": log.source_country,
                "destination_country": log.destination_country,
                "profile_id": log.profile_id,
                "details": log.details
            }
            for log in logs
        ]
        
        return jsonify({
            "logs": logs_data,
            "total": len(logs_data)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/logs/export', methods=['GET'])
def export_logs():
    """Export logs in various formats"""
    try:
        format_type = request.args.get('format', 'json')
        
        if format_type == 'csv':
            csv_data = logger.export_logs('csv')
            return csv_data, 200, {
                'Content-Type': 'text/csv',
                'Content-Disposition': 'attachment; filename=vfs_logs.csv'
            }
        elif format_type == 'json':
            json_data = logger.export_logs('json')
            return json_data, 200, {
                'Content-Type': 'application/json',
                'Content-Disposition': 'attachment; filename=vfs_logs.json'
            }
        else:
            return jsonify({"error": "Unsupported format. Use 'csv' or 'json'"}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/profiles/import/csv', methods=['POST'])
def import_profiles_csv():
    """Bulk import profiles from uploaded CSV file."""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided. Send a multipart/form-data with field 'file'"}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "Empty filename"}), 400

        import csv
        import io

        stream = io.StringIO(file.stream.read().decode("utf-8-sig"), newline=None)
        reader = csv.DictReader(stream)
        rows = list(reader)

        if not rows:
            return jsonify({"error": "CSV file is empty or has no data rows"}), 400

        result = profile_manager.bulk_import_from_csv(rows)
        return jsonify({
            "message": f"Import complete: {result['imported']} imported, {result['skipped']} skipped",
            **result
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/profiles/export/csv', methods=['GET'])
def export_profiles_csv():
    """Export all profiles as a CSV file."""
    try:
        csv_data = profile_manager.export_profiles('csv')
        return csv_data, 200, {
            'Content-Type': 'text/csv',
            'Content-Disposition': 'attachment; filename=vfs_profiles.csv',
        }
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/profiles/template/csv', methods=['GET'])
def download_csv_template():
    """Return a blank CSV template for bulk profile upload."""
    template = (
        "profile_id,full_name,passport_number,date_of_birth,passport_expiry,"
        "nationality,email,phone,priority\n"
        ",João Silva,AO123456789,1990-05-15,2028-06-01,Angolan,joao@email.com,+244923456789,high\n"
    )
    return template, 200, {
        'Content-Type': 'text/csv',
        'Content-Disposition': 'attachment; filename=profiles_template.csv',
    }


# Resolve config path relative to this file's location (dashboard/)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, '..', 'config', 'config.ini')


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    try:
        config = {}
        if os.path.exists(CONFIG_PATH):
            import configparser
            parser = configparser.ConfigParser()
            parser.read(CONFIG_PATH)
            for section_name in parser.sections():
                config[section_name] = dict(parser[section_name])
        return jsonify(config)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/config', methods=['POST'])
def update_config():
    """Update configuration"""
    try:
        data = request.get_json()
        config_path = CONFIG_PATH
        
        import configparser
        parser = configparser.ConfigParser()
        
        if os.path.exists(config_path):
            parser.read(config_path)
        
        # Update sections
        for section, values in data.items():
            if not parser.has_section(section):
                parser.add_section(section)
            
            for key, value in values.items():
                parser.set(section, key, str(value))
        
        # Write back to file
        with open(config_path, 'w') as f:
            parser.write(f)
        
        return jsonify({"message": "Configuration updated successfully"})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def run_bot_background(bot_instance, args):
    """Run bot in background thread"""
    try:
        bot_instance.run_appointment_monitoring(args)
    except Exception as e:
        logger.log_event(
            EventType.SYSTEM_ERROR,
            args.source_country_code,
            args.destination_country_code,
            f"Bot crashed: {str(e)}",
            level=LogLevel.CRITICAL
        )
    finally:
        global bot_status
        bot_status = "stopped"


def calculate_uptime():
    """Calculate bot uptime"""
    if session_stats["startTime"]:
        uptime = datetime.now() - session_stats["startTime"]
        hours = uptime.total_seconds() // 3600
        minutes = (uptime.total_seconds() % 3600) // 60
        return f"{int(hours)}h {int(minutes)}m"
    return "0h 0m"


def update_session_stats():
    """Update session statistics from logger"""
    try:
        if logger.session_stats:
            session_stats.update({
                "slotsDetected": logger.session_stats.get("slots_detected", 0),
                "bookingAttempts": logger.session_stats.get("booking_attempts", 0),
                "bookingSuccesses": logger.session_stats.get("booking_successes", 0),
                "successRate": logger._calculate_success_rate() if hasattr(logger, '_calculate_success_rate') else 0
            })
    except Exception as e:
        print(f"Error updating session stats: {e}")


if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('../logs', exist_ok=True)
    
    print("🚀 Starting VFS Dashboard API Server...")
    print("📊 Dashboard available at: http://localhost:5000")
    print("🔧 API endpoints available at: http://localhost:5000/api")
    
    app.run(host='0.0.0.0', port=5000, debug=True)