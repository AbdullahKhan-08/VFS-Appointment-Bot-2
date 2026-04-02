import json
import logging
import os
import sqlite3
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class ApplicantProfile:
    """Data class for applicant profile information"""
    profile_id: str
    full_name: str
    passport_number: str
    date_of_birth: str
    passport_expiry: str
    nationality: str
    email: str
    phone: str
    priority: str = "normal"  # high, normal, low
    created_at: str = None
    updated_at: str = None

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = datetime.now().isoformat()


class ProfileManager:
    """
    Manages robust relational storage of applicant profiles via PostgreSQL/SQLite DB
    """

    def __init__(self, db_file: str = "vfs_profiles.db"):
        if db_file.endswith(".json"):
            # We intercept legacy json paths and pivot to the same directory db
            self.legacy_json = db_file
            self.db_file = db_file.rsplit('.', 1)[0] + ".db"
        else:
            self.db_file = db_file
            self.legacy_json = None

        self._init_db()
        self._migrate_legacy_data()

    def _get_connection(self):
        """Returns a configured SQLite connection and cursor"""
        conn = sqlite3.connect(self.db_file, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Create the profiles database schema table"""
        conn = self._get_connection()
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS profiles (
                profile_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                passport_number TEXT NOT NULL,
                date_of_birth TEXT,
                passport_expiry TEXT,
                nationality TEXT,
                email TEXT,
                phone TEXT,
                priority TEXT,
                created_at TEXT,
                updated_at TEXT
            )
        ''')
        conn.commit()
        conn.close()

    def _migrate_legacy_data(self):
        """Migrate any existing JSON profile architectures to the DB on boot up"""
        if self.legacy_json and os.path.exists(self.legacy_json):
            try:
                with open(self.legacy_json, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                if data:
                    logging.info(f"Relational Migration: Moving {len(data)} profiles from legacy JSON to DB...")
                    for profile_id, profile_data in data.items():
                        profile = ApplicantProfile(**profile_data)
                        self.add_profile(profile)
                
                # Backup to prevent infinite re-migrations on subsequent launches
                os.rename(self.legacy_json, self.legacy_json + ".backup")
                logging.info("VFS Database migration pipeline complete.")
            except Exception as e:
                logging.error(f"Failed to migrate legacy JSON: {str(e)}")

    def _row_to_profile(self, row) -> ApplicantProfile:
        data = dict(row)
        return ApplicantProfile(**data)

    def add_profile(self, profile: ApplicantProfile) -> bool:
        """Add a new applicant profile"""
        try:
            conn = self._get_connection()
            c = conn.cursor()
            c.execute('''
                INSERT INTO profiles(profile_id, full_name, passport_number, date_of_birth, 
                                     passport_expiry, nationality, email, phone, priority, created_at, updated_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?)
            ''', (profile.profile_id, profile.full_name, profile.passport_number, profile.date_of_birth,
                  profile.passport_expiry, profile.nationality, profile.email, profile.phone,
                  profile.priority, profile.created_at, profile.updated_at))
            conn.commit()
            conn.close()
            logging.info(f"Added generated profile mapping physically to DB: {profile.profile_id}")
            return True
        except sqlite3.IntegrityError:
            # Automatic cascading updates if importing over an existing ID tag
            return self.update_profile(profile.profile_id, asdict(profile))
        except Exception as e:
            logging.error(f"Database insertion crash: {str(e)}")
            return False

    def update_profile(self, profile_id: str, updates: Dict) -> bool:
        """Update an existing profile via strictly parameterized query sets"""
        try:
            conn = self._get_connection()
            c = conn.cursor()
            
            updates.pop('profile_id', None)
            updates.pop('created_at', None) # DO not alter boot timestamp
            updates['updated_at'] = datetime.now().isoformat()
            
            set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
            values = list(updates.values())
            values.append(profile_id)
            
            c.execute(f"UPDATE profiles SET {set_clause} WHERE profile_id = ?", values)
            updated = c.rowcount > 0
            conn.commit()
            conn.close()
            if updated:
                logging.info(f"Re-aligned database values for: {profile_id}")
            return updated
        except Exception as e:
            logging.error(f"Error querying update node profile via DB: {str(e)}")
            return False

    def delete_profile(self, profile_id: str) -> bool:
        """Delete a profile entirely from the DB matrix"""
        try:
            conn = self._get_connection()
            c = conn.cursor()
            c.execute("DELETE FROM profiles WHERE profile_id = ?", (profile_id,))
            deleted = c.rowcount > 0
            conn.commit()
            conn.close()
            return deleted
        except Exception as e:
            logging.error(f"Error deleting profile query via DB: {str(e)}")
            return False

    def get_profile(self, profile_id: str) -> Optional[ApplicantProfile]:
        """Get a specific profile lookup node"""
        try:
            conn = self._get_connection()
            c = conn.cursor()
            c.execute("SELECT * FROM profiles WHERE profile_id = ?", (profile_id,))
            row = c.fetchone()
            conn.close()
            if row:
                return self._row_to_profile(row)
            return None
        except Exception as e:
            logging.error(f"Error fetching profile map link: {str(e)}")
            return None

    def get_all_profiles(self) -> List[ApplicantProfile]:
        """Extract all indexed profiles universally"""
        try:
            conn = self._get_connection()
            c = conn.cursor()
            c.execute("SELECT * FROM profiles")
            rows = c.fetchall()
            conn.close()
            return [self._row_to_profile(row) for row in rows]
        except Exception as e:
            logging.error(f"Error looping database lists: {str(e)}")
            return []

    def get_profiles_by_priority(self, priority: str) -> List[ApplicantProfile]:
        """Get profiles filtered by exact DB match priority"""
        try:
            conn = self._get_connection()
            c = conn.cursor()
            c.execute("SELECT * FROM profiles WHERE priority = ?", (priority,))
            rows = c.fetchall()
            conn.close()
            return [self._row_to_profile(row) for row in rows]
        except Exception as e:
            logging.error(f"Error fetching filtered priority matrices matching DB: {str(e)}")
            return []

    def get_high_priority_profiles(self) -> List[ApplicantProfile]:
        """Fetch profiles flagged highest explicitly natively"""
        return self.get_profiles_by_priority("high")

    def bulk_import_from_csv(self, rows: list) -> dict:
        """Import profiles natively via CSV stream mapping to DB instances.
        
        Expected CSV columns: full_name, passport_number, date_of_birth,
        passport_expiry, nationality, email, phone, priority, profile_id
        """
        imported = 0
        skipped = 0
        errors = []

        for i, row in enumerate(rows, start=2):
            try:
                row = {k.strip().lower().replace(' ', '_'): v.strip() for k, v in row.items() if v}

                full_name = row.get('full_name', '')
                passport_number = row.get('passport_number', '')
                date_of_birth = row.get('date_of_birth', '')
                passport_expiry = row.get('passport_expiry', '')
                nationality = row.get('nationality', 'Angolan')
                email = row.get('email', '')
                phone = row.get('phone', '')
                priority = row.get('priority', 'normal')
                profile_id = row.get('profile_id', '') or f"csv_{passport_number}_{int(datetime.now().timestamp())}"

                if not full_name or not passport_number or not email:
                    errors.append(f"Row {i}: Missing required field (full_name, passport_number or email)")
                    skipped += 1
                    continue

                profile = ApplicantProfile(
                    profile_id=profile_id, full_name=full_name, passport_number=passport_number,
                    date_of_birth=date_of_birth, passport_expiry=passport_expiry,
                    nationality=nationality, email=email, phone=phone, priority=priority
                )

                if self.add_profile(profile):
                    imported += 1
                else:
                    skipped += 1
                    errors.append(f"Row {i}: Failed to save profile object binding to {full_name}")

            except Exception as e:
                errors.append(f"Row {i}: {str(e)}")
                skipped += 1

        return {"imported": imported, "skipped": skipped, "errors": errors}

    def export_profiles(self, format: str = "json") -> str:
        """Stream profile sets out to specified static file format strings"""
        profiles = self.get_all_profiles()
        try:
            if format.lower() == "json":
                return json.dumps({p.profile_id: asdict(p) for p in profiles}, indent=2)
            elif format.lower() == "csv":
                if not profiles:
                    return ""
                
                import csv
                import io
                
                output = io.StringIO()
                fieldnames = ["profile_id", "full_name", "passport_number", "date_of_birth", 
                             "passport_expiry", "nationality", "email", "phone", "priority"]
                
                writer = csv.DictWriter(output, fieldnames=fieldnames)
                writer.writeheader()
                
                for profile in profiles:
                    writer.writerow({field: getattr(profile, field) for field in fieldnames})
                
                return output.getvalue()
            else:
                raise ValueError(f"Unsupported explicit data layout: {format}")
                
        except Exception as e:
            logging.error(f"Error building exports via pipeline context layer object: {str(e)}")
            return ""

    def validate_profile(self, profile: ApplicantProfile) -> List[str]:
        """Validate profile string inputs mapping accurately to criteria values"""
        errors = []
        
        if not profile.full_name or len(profile.full_name.strip()) < 2:
            errors.append("Full name mapping must be set completely (min 2 tokens characters string format)")
        if not profile.passport_number or len(profile.passport_number.strip()) < 6:
            errors.append("Passport credentials string sequence expects minimum scale size of 6 identifiers formats")
            
        return errors