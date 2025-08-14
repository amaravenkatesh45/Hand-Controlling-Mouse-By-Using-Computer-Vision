import sqlite3
import datetime
from typing import Optional, List, Dict
import json

class DatabaseManager:
    def __init__(self, db_path: str = "virtual_mouse.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Sessions table to track usage
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_type TEXT NOT NULL,
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_time TIMESTAMP,
                duration_seconds INTEGER,
                status TEXT DEFAULT 'active'
            )
        ''')
        
        # Photos table to store captured images metadata
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS photos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                capture_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                file_size INTEGER,
                session_id INTEGER,
                FOREIGN KEY (session_id) REFERENCES sessions (id)
            )
        ''')
        
        # Settings table for user preferences
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_name TEXT UNIQUE NOT NULL,
                setting_value TEXT NOT NULL,
                updated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def start_session(self, session_type: str) -> int:
        """Start a new session and return session ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO sessions (session_type, start_time, status)
            VALUES (?, ?, 'active')
        ''', (session_type, datetime.datetime.now()))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return session_id
    
    def end_session(self, session_id: int):
        """End a session and calculate duration"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get start time
        cursor.execute('SELECT start_time FROM sessions WHERE id = ?', (session_id,))
        result = cursor.fetchone()
        
        if result:
            start_time = datetime.datetime.fromisoformat(result[0])
            end_time = datetime.datetime.now()
            duration = int((end_time - start_time).total_seconds())
            
            cursor.execute('''
                UPDATE sessions 
                SET end_time = ?, duration_seconds = ?, status = 'completed'
                WHERE id = ?
            ''', (end_time, duration, session_id))
        
        conn.commit()
        conn.close()
    
    def save_photo(self, filename: str, file_size: int, session_id: Optional[int] = None) -> int:
        """Save photo metadata to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO photos (filename, file_size, session_id, capture_time)
            VALUES (?, ?, ?, ?)
        ''', (filename, file_size, session_id, datetime.datetime.now()))
        
        photo_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return photo_id
    
    def get_sessions(self, limit: int = 50) -> List[Dict]:
        """Get recent sessions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, session_type, start_time, end_time, duration_seconds, status
            FROM sessions 
            ORDER BY start_time DESC 
            LIMIT ?
        ''', (limit,))
        
        sessions = []
        for row in cursor.fetchall():
            sessions.append({
                'id': row[0],
                'session_type': row[1],
                'start_time': row[2],
                'end_time': row[3],
                'duration_seconds': row[4],
                'status': row[5]
            })
        
        conn.close()
        return sessions
    
    def get_photos(self, limit: int = 20) -> List[Dict]:
        """Get recent photos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, filename, capture_time, file_size, session_id
            FROM photos 
            ORDER BY capture_time DESC 
            LIMIT ?
        ''', (limit,))
        
        photos = []
        for row in cursor.fetchall():
            photos.append({
                'id': row[0],
                'filename': row[1],
                'capture_time': row[2],
                'file_size': row[3],
                'session_id': row[4]
            })
        
        conn.close()
        return photos
    
    def get_session_stats(self) -> Dict:
        """Get session statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total sessions by type
        cursor.execute('''
            SELECT session_type, COUNT(*) as count, 
                   AVG(duration_seconds) as avg_duration,
                   SUM(duration_seconds) as total_duration
            FROM sessions 
            WHERE status = 'completed'
            GROUP BY session_type
        ''')
        
        stats = {}
        for row in cursor.fetchall():
            stats[row[0]] = {
                'count': row[1],
                'avg_duration': round(row[2] if row[2] else 0, 2),
                'total_duration': row[3] if row[3] else 0
            }
        
        # Total photos
        cursor.execute('SELECT COUNT(*) FROM photos')
        total_photos = cursor.fetchone()[0]
        
        conn.close()
        return {
            'session_stats': stats,
            'total_photos': total_photos
        }
    
    def save_setting(self, setting_name: str, setting_value: str):
        """Save or update a setting"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO settings (setting_name, setting_value, updated_time)
            VALUES (?, ?, ?)
        ''', (setting_name, setting_value, datetime.datetime.now()))
        
        conn.commit()
        conn.close()
    
    def get_setting(self, setting_name: str, default_value: str = "") -> str:
        """Get a setting value"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT setting_value FROM settings WHERE setting_name = ?', (setting_name,))
        result = cursor.fetchone()
        
        conn.close()
        return result[0] if result else default_value
