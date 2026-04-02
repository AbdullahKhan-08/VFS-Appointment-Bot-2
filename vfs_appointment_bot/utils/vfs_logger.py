import logging
import json
import csv
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum


class LogLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class EventType(Enum):
    SLOT_DETECTED = "SLOT_DETECTED"
    BOOKING_ATTEMPT = "BOOKING_ATTEMPT"
    BOOKING_SUCCESS = "BOOKING_SUCCESS"
    BOOKING_FAILED = "BOOKING_FAILED"
    CAPTCHA_DETECTED = "CAPTCHA_DETECTED"
    CAPTCHA_SOLVED = "CAPTCHA_SOLVED"
    LOGIN_SUCCESS = "LOGIN_SUCCESS"
    LOGIN_FAILED = "LOGIN_FAILED"
    PROXY_ROTATION = "PROXY_ROTATION"
    RATE_LIMITED = "RATE_LIMITED"
    SYSTEM_ERROR = "SYSTEM_ERROR"
    SYSTEM_START = "SYSTEM_START"
    SYSTEM_INFO = "SYSTEM_INFO"
    SYSTEM_STOP = "SYSTEM_STOP"


@dataclass
class LogEntry:
    """Structured log entry for VFS bot activities"""
    timestamp: str
    event_type: str
    source_country: str
    destination_country: str
    profile_id: Optional[str]
    message: str
    details: Dict
    level: str = "INFO"
    session_id: Optional[str] = None


class VFSLogger:
    """Comprehensive logging system for VFS appointment bot"""
    
    def __init__(self, log_dir: str = "logs", max_files: int = 100):
        self.log_dir = log_dir
        self.max_files = max_files
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create log directory
        os.makedirs(log_dir, exist_ok=True)
        
        # Setup file handlers
        self.setup_logging()
        
        # Initialize log storage
        self.daily_logs: List[LogEntry] = []
        self.session_stats = {
            "start_time": datetime.now(),
            "slots_detected": 0,
            "booking_attempts": 0,
            "booking_successes": 0,
            "booking_failures": 0,
            "captcha_encounters": 0,
            "proxy_rotations": 0,
            "rate_limits": 0,
            "errors": 0
        }
    
    def setup_logging(self):
        """Setup logging configuration"""
        # Create formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(detailed_formatter)
        
        # File handlers
        log_filename = f"vfs_bot_{self.session_id}.log"
        json_filename = f"vfs_bot_{self.session_id}.json"
        
        file_handler = logging.FileHandler(os.path.join(self.log_dir, log_filename))
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        
        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        root_logger.addHandler(console_handler)
        root_logger.addHandler(file_handler)
        
        self.json_log_path = os.path.join(self.log_dir, json_filename)
        self.logger = logging.getLogger("VFSBot")
    
    def log_event(self, event_type: EventType, source_country: str, destination_country: str,
                  message: str, profile_id: Optional[str] = None, details: Optional[Dict] = None,
                  level: LogLevel = LogLevel.INFO):
        """Log a structured event"""
        
        entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            event_type=event_type.value,
            source_country=source_country,
            destination_country=destination_country,
            profile_id=profile_id,
            message=message,
            details=details or {},
            level=level.value,
            session_id=self.session_id
        )
        
        # Add to daily logs
        self.daily_logs.append(entry)
        
        # Update session statistics
        self._update_session_stats(event_type)
        
        # Log to file
        log_method = getattr(self.logger, level.value.lower())
        log_method(f"[{event_type.value}] {message}")
        
        # Save to JSON
        self._save_json_log(entry)
    
    def _update_session_stats(self, event_type: EventType):
        """Update session statistics based on event type"""
        if event_type == EventType.SLOT_DETECTED:
            self.session_stats["slots_detected"] += 1
        elif event_type == EventType.BOOKING_ATTEMPT:
            self.session_stats["booking_attempts"] += 1
        elif event_type == EventType.BOOKING_SUCCESS:
            self.session_stats["booking_successes"] += 1
        elif event_type == EventType.BOOKING_FAILED:
            self.session_stats["booking_failures"] += 1
        elif event_type == EventType.CAPTCHA_DETECTED:
            self.session_stats["captcha_encounters"] += 1
        elif event_type == EventType.PROXY_ROTATION:
            self.session_stats["proxy_rotations"] += 1
        elif event_type == EventType.RATE_LIMITED:
            self.session_stats["rate_limits"] += 1
        elif event_type == EventType.SYSTEM_ERROR:
            self.session_stats["errors"] += 1
    
    def _save_json_log(self, entry: LogEntry):
        """Save log entry to JSON file"""
        try:
            log_data = []
            if os.path.exists(self.json_log_path):
                with open(self.json_log_path, 'r') as f:
                    log_data = json.load(f)
            
            log_data.append(asdict(entry))
            
            with open(self.json_log_path, 'w') as f:
                json.dump(log_data, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Failed to save JSON log: {str(e)}")
    
    def get_session_report(self) -> Dict:
        """Generate comprehensive session report"""
        duration = datetime.now() - self.session_stats["start_time"]
        
        return {
            "session_id": self.session_id,
            "duration_minutes": duration.total_seconds() / 60,
            "statistics": self.session_stats,
            "success_rate": self._calculate_success_rate(),
            "performance_metrics": self._calculate_performance_metrics()
        }
    
    def _calculate_success_rate(self) -> float:
        """Calculate booking success rate"""
        total_bookings = self.session_stats["booking_successes"] + self.session_stats["booking_failures"]
        if total_bookings == 0:
            return 0.0
        return (self.session_stats["booking_successes"] / total_bookings) * 100
    
    def _calculate_performance_metrics(self) -> Dict:
        """Calculate performance metrics"""
        duration = (datetime.now() - self.session_stats["start_time"]).total_seconds()
        
        return {
            "slots_per_hour": (self.session_stats["slots_detected"] / duration) * 3600 if duration > 0 else 0,
            "avg_time_between_slots": duration / self.session_stats["slots_detected"] if self.session_stats["slots_detected"] > 0 else 0,
            "captcha_solve_rate": self._calculate_captcha_solve_rate()
        }
    
    def _calculate_captcha_solve_rate(self) -> float:
        """Calculate captcha solving success rate"""
        # This would need tracking of captcha solves vs attempts
        # For now, return placeholder
        return 85.0  # Placeholder
    
    def export_logs(self, format: str = "csv", date_filter: Optional[str] = None) -> str:
        """Export logs in various formats"""
        
        # Filter logs by date if specified
        logs_to_export = self.daily_logs
        if date_filter:
            try:
                filter_date = datetime.fromisoformat(date_filter).date()
                logs_to_export = [
                    log for log in self.daily_logs 
                    if datetime.fromisoformat(log.timestamp).date() == filter_date
                ]
            except ValueError:
                self.logger.warning(f"Invalid date filter: {date_filter}")
        
        if format.lower() == "csv":
            return self._export_csv(logs_to_export)
        elif format.lower() == "json":
            return self._export_json(logs_to_export)
        elif format.lower() == "txt":
            return self._export_txt(logs_to_export)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def _export_csv(self, logs: List[LogEntry]) -> str:
        """Export logs as CSV"""
        import io
        import csv
        
        output = io.StringIO()
        fieldnames = ["timestamp", "event_type", "source_country", "destination_country", 
                     "profile_id", "message", "level", "session_id"]
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        for log in logs:
            writer.writerow({
                "timestamp": log.timestamp,
                "event_type": log.event_type,
                "source_country": log.source_country,
                "destination_country": log.destination_country,
                "profile_id": log.profile_id or "",
                "message": log.message,
                "level": log.level,
                "session_id": log.session_id or ""
            })
        
        return output.getvalue()
    
    def _export_json(self, logs: List[LogEntry]) -> str:
        """Export logs as JSON"""
        return json.dumps([asdict(log) for log in logs], indent=2)
    
    def _export_txt(self, logs: List[LogEntry]) -> str:
        """Export logs as plain text"""
        output = []
        for log in logs:
            output.append(f"[{log.timestamp}] {log.level} - {log.event_type}: {log.message}")
        
        return "\n".join(output)
    
    def cleanup_old_logs(self, days_to_keep: int = 30):
        """Clean up log files older than specified days"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            
            for filename in os.listdir(self.log_dir):
                file_path = os.path.join(self.log_dir, filename)
                
                # Check file modification time
                file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
                
                if file_mtime < cutoff_date:
                    os.remove(file_path)
                    self.logger.info(f"Removed old log file: {filename}")
                    
        except Exception as e:
            self.logger.error(f"Error cleaning up old logs: {str(e)}")
    
    def get_logs_by_event_type(self, event_type: EventType) -> List[LogEntry]:
        """Get logs filtered by event type"""
        return [log for log in self.daily_logs if log.event_type == event_type.value]
    
    def get_logs_by_profile(self, profile_id: str) -> List[LogEntry]:
        """Get logs for a specific profile"""
        return [log for log in self.daily_logs if log.profile_id == profile_id]
    
    def get_error_logs(self) -> List[LogEntry]:
        """Get all error logs"""
        return [log for log in self.daily_logs if log.level in ["ERROR", "CRITICAL"]]