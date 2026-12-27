"""Personal AI OS - Database Module"""

import sqlite3
import os
import mimetypes
from typing import Optional, List, Dict, Any
from datetime import datetime
from .config import settings
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base


# Database path
DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "database.db"
)

# Ensure data directory exists
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# SQLAlchemy engine for future ORM support
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False, connect_args={"check_same_thread": False})

# SQLAlchemy base for ORM models
Base = declarative_base()


def get_connection():
    """Get a database connection with row factory set for Pydantic compatibility."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def execute(sql: str, params: tuple = None):
    """Execute a SQL statement and return the connection for further operations."""
    conn = get_connection()
    try:
        if params:
            conn.execute(sql, params)
        else:
            conn.execute(sql)
        conn.commit()
        return conn
    except Exception:
        conn.rollback()
        raise


def fetch_one(sql: str, params: tuple = None):
    """Fetch a single row."""
    conn = get_connection()
    try:
        if params:
            result = conn.execute(sql, params).fetchone()
        else:
            result = conn.execute(sql).fetchone()
        return result
    finally:
        conn.close()


def fetch_all(sql: str, params: tuple = None):
    """Fetch all rows."""
    conn = get_connection()
    try:
        if params:
            results = conn.execute(sql, params).fetchall()
        else:
            results = conn.execute(sql).fetchall()
        return results
    finally:
        conn.close()


# Base model for Pydantic-integrated SQLAlchemy models (if needed later)
class BaseModel(BaseModel):
    """Base model class for future SQLAlchemy integration."""
    pass


def create_tables():
    """Create all database tables on first startup."""
    conn = get_connection()
    try:
        # Memories table - long-term memory storage
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                value TEXT NOT NULL,
                project TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Projects table - project profiles
        conn.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # File index table - indexed files for search
        conn.execute("""
            CREATE TABLE IF NOT EXISTS file_index (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                path TEXT UNIQUE NOT NULL,
                content TEXT,
                file_type TEXT,
                last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                project TEXT,
                indexed BOOLEAN DEFAULT 1
            )
        """)
        
        # Activity log table - operation tracking
        conn.execute("""
            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT,
                agent TEXT,
                model TEXT,
                tool TEXT,
                target_device TEXT,
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                duration REAL,
                permission_state TEXT,
                result TEXT,
                verification_status TEXT,
                error_details TEXT
            )
        """)
        
        # Device status table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS device_status (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_type TEXT NOT NULL,
                device_id TEXT,
                connection_state TEXT DEFAULT "disconnected",
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_heartbeat TIMESTAMP,
                firmware_version TEXT,
                sensor_data TEXT
            )
        """)
        
        # Model configuration table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS model_config (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_name TEXT UNIQUE NOT NULL,
                model_type TEXT DEFAULT "cloud",
                api_endpoint TEXT,
                last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                success_count INTEGER DEFAULT 0,
                failure_count INTEGER DEFAULT 0
            )
        """)
        
        # FTS5 virtual table for memory search
        conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts
            USING fts5(content, content='memories')
        """)
        
        # FTS5 virtual table for file content search
        conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS file_index_fts
            USING fts5(content, content='file_index')
        """)
        
        conn.commit()
    finally:
        conn.close()


# File type detection
def detect_file_type(filepath: str) -> str:
    """Detect file type based on extension and content."""
    ext = os.path.splitext(filepath)[1].lower()
    
    type_map = {
        '.txt': 'text',
        '.md': 'markdown',
        '.pdf': 'pdf',
        '.json': 'json',
        '.py': 'python',
        '.js': 'javascript',
        '.ts': 'typescript',
        '.html': 'html',
        '.css': 'css',
        '.yaml': 'yaml',
        '.yml': 'yaml',
        '.toml': 'toml',
        '.cfg': 'config',
        '.ini': 'config',
        '.yml': 'yaml',
        '.rc': 'config',
    }
    
    if ext in type_map:
        return type_map[ext]
    
    # Try MIME type detection
    mime, _ = mimetypes.guess_type(filepath)
    if mime:
        mime_type = mime.split('/')[0]
        if mime_type in ('text', 'application'):
            # More specific detection for known types
            if mime == 'application/json':
                return 'json'
            if mime in ('text/html',):
                return 'html'
            if mime in ('text/css',):
                return 'css'
    
    return 'unknown'


def read_file_content(filepath: str) -> Optional[str]:
    """Read and return file content, handling various formats."""
    ext = os.path.splitext(filepath)[1].lower()
    
    try:
        if ext == '.txt':
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        
        elif ext == '.md':
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        
        elif ext == '.pdf':
            # Use pypdf to extract text
            try:
                import pypdf
                reader = pypdf.PdfReader(filepath)
                text_parts = []
                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
                return '\n'.join(text_parts)
            except Exception:
                return None
        
        elif ext == '.json':
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return json.dumps(data, indent=2)
        
        elif ext == '.py':
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        
        elif ext == '.js':
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        
        elif ext == '.ts':
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        
        elif ext == '.html':
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        
        elif ext == '.css':
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        
        elif ext in ('.yaml', '.yml'):
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        
        elif ext == '.toml':
            import toml
            with open(filepath, 'r', encoding='utf-8') as f:
                data = toml.load(f)
                return json.dumps(data, indent=2)
        
        elif ext == '.cfg':
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        
        elif ext == '.ini':
            import configparser
            config = configparser.ConfigParser()
            config.read(filepath)
            return str(config)
        
        elif ext == '.pyx':
            # Python-like files
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        
        elif ext in ('.xml',):
            import xml.etree.ElementTree as ET
            try:
                tree = ET.parse(filepath)
                return ET.tostree(tree.getroot()).text if hasattr(ET, 'tostree') else ET.tostring(tree.getroot(), encoding='unicode')
            except Exception:
                return None
        
        else:
            # Try generic text reading
            try:
                with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                    return f.read()
            except Exception:
                return None
    
    except Exception:
        return None


# Directory scanning - exclude certain patterns
EXCLUDED_PATTERNS = [
    '.git',          # Git directories
    '__pycache__',   # Python cache
    'venv',          # Virtual environments
    '.venv',         # Virtual environments (dot prefix)
    'env',           # Environment directories
    '.env',          # Dot-env files (as directories)
    'node_modules',  # Node.js modules
    '.next',         # Next.js build output
    'dist',          # Distribution directories
    'build',         # Build directories
    'target',        # Build targets
    '.cache',        # Cache directories
    '*.pyc',         # Python bytecode
    '.svelte',       # Svelte output
]

def should_exclude(path: str) -> bool:
    """Check if a path should be excluded from indexing."""
    path_lower = path.lower()
    for pattern in EXCLUDED_PATTERNS:
        if pattern.lower() in path_lower:
            return True
    return False


def get_project_files(project_path: str) -> List[str]:
    """Get all files in a project directory, excluding unwanted patterns."""
    files = []
    try:
        for root, dirs, filenames in os.walk(project_path):
            # Filter excluded directories
            dirs[:] = [d for d in dirs if not should_exclude(os.path.join(root, d))]
            
            for filename in filenames:
                filepath = os.path.join(root, filename)
                # Skip if path should be excluded
                if should_exclude(filepath):
                    continue
                # Only include readable files under reasonable size
                try:
                    size = os.path.getsize(filepath)
                    if size <= 10 * 1024 * 1024:  # 10MB max per file
                        files.append(filepath)
                except OSError:
                    continue
    except Exception:
        pass
    
    return files


def index_file(filepath: str, project: str = '') -> Optional[Dict[str, Any]]:
    """Index a single file: read content, detect type, store in database."""
    file_type = detect_file_type(filepath)
    content = read_file_content(filepath)
    
    if content is None:
        return None
    
    # Truncate very large content
    max_content_size = 100000
    if len(content) > max_content_size:
        content = content[:max_content_size] + "\n... [truncated] ..."
    
    try:
        conn = get_connection()
        try:
            # Check if already indexed
            existing = fetch_one(
                "SELECT id FROM file_index WHERE path = ?",
                (filepath,)
            )
            
            if existing:
                # Update existing entry
                execute(
                    """UPDATE file_index 
                       SET content = ?, file_type = ?, last_modified = CURRENT_TIMESTAMP, indexed = 1
                       WHERE path = ?""",
                    (content, file_type, filepath)
                )
            else:
                # Insert new entry
                execute(
                    """INSERT INTO file_index (path, content, file_type, project, last_modified, indexed)
                       VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, 1)""",
                    (filepath, content, file_type, project)
                )
            
            # Update FTS5 index
            try:
                # Remove old FTS entry if exists
                fetch_one(
                    "DELETE FROM file_index_fts WHERE rowid = (SELECT id FROM file_index WHERE path = ?)",
                    (filepath,)
                )
                # Add new FTS entry
                fetch_one(
                    """INSERT INTO file_index_fts (rowid, content)
                       SELECT id, content FROM file_index WHERE path = ?""",
                    (filepath,)
                )
            except Exception:
                pass  # FTS5 update is best-effort
            
            conn.commit()
            
            return {
                "id": fetch_one("SELECT last_insert_rowid()")[0] if False else 0,
                "path": filepath,
                "file_type": file_type,
                "content_length": len(content),
                "indexed": True,
                "project": project,
            }
        finally:
            conn.close()
    except Exception as e:
        # Log error but don't crash
        print(f"Error indexing {filepath}: {e}")
        return None


def rebuild_file_fts() -> Dict[str, Any]:
    """Rebuild the FTS5 index for all files."""
    conn = get_connection()
    try:
        # Drop and recreate FTS5 index
        conn.execute("DROP TABLE IF EXISTS file_index_fts")
        conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS file_index_fts
            USING fts5(content, content='file_index')
        """)
        
        # Re-populate from file_index
        rows = fetch_all("SELECT id, content FROM file_index WHERE indexed = 1")
        for row in rows:
            row_id = row[0] if row else 0
            content = row[1] if row else ""
            if content:
                conn.execute(
                    """INSERT INTO file_index_fts (rowid, content) VALUES (?, ?)""",
                    (row_id, content)
                )
        
        conn.commit()
        
        return {
            "total_files": len(rows),
            "indexed_files": sum(1 for r in rows if r and r[1]),
        }
    finally:
        conn.close()


def search_files(q: str, file_type: str = None, project: str = None) -> Dict[str, Any]:
    """Search files by content using FTS5."""
    try:
        # Build the FTS5 query
        fts_query = f"{q}"
        params = [fts_query]
        
        if file_type:
            fts_query += f" AND file_type={file_type}"
        
        if project:
            # Search in project column
            rows = fetch_all(
                f"""SELECT f.* FROM file_index f
                   JOIN file_index_fts ft ON f.rowid = ft.rowid
                   WHERE file_index_fts MATCH ?
                     AND (f.path LIKE ? OR f.project LIKE ?)""",
                (fts_query, f"%{project}%", f"%{project}%")
            )
        else:
            rows = fetch_all(
                f"""SELECT f.* FROM file_index f
                   JOIN file_index_fts ft ON f.rowid = ft.rowid
                   WHERE file_index_fts MATCH ?""",
                params
            )
        
        # Enhance results with snippet information
        results = []
        for row in rows:
            path = row[1] if len(row) > 1 else ""
            content = row[2] if len(row) > 2 else ""
            file_type_val = row[3] if len(row) > 3 else ""
            last_modified = row[4] if len(row) > 4 else None
            proj = row[5] if len(row) > 5 else ""
            
            # Simple snippet extraction
            query_lower = q.lower()
            content_lower = content.lower()
            snippet = ""
            if query_lower in content_lower:
                idx = content_lower.index(query_lower)
                start = max(0, idx - 100)
                end = min(len(content), idx + 100)
                snippet = content[start:end]
                if start > 0:
                    snippet = "..." + snippet
                if end < len(content):
                    snippet = snippet + "..."
            
            results.append({
                "path": path,
                "file_type": file_type_val,
                "last_modified": str(last_modified) if last_modified else "",
                "project": proj,
                "snippet": snippet,
                "content_length": len(content) if content else 0,
            })
        
        return {
            "results": results,
            "query": q,
            "total": len(results),
        }
    except Exception as e:
        return {"results": [], "query": q, "error": str(e), "total": 0}


def get_indexing_statistics() -> Dict[str, Any]:
    """Get indexing statistics."""
    conn = get_connection()
    try:
        # Total files indexed
        total = fetch_one("SELECT COUNT(*) FROM file_index")[0] if fetch_one("SELECT COUNT(*) FROM file_index") else 0
        
        # By file type
        type_rows = fetch_all(
            "SELECT file_type, COUNT(*) as count FROM file_index WHERE file_type != 'unknown' GROUP BY file_type"
        )
        by_type = {row[0]: row[1] for row in type_rows if row[0]}
        
        # By project
        proj_rows = fetch_all(
            "SELECT project, COUNT(*) as count FROM file_index WHERE project IS NOT NULL AND project != '' GROUP BY project"
        )
        by_project = {row[0]: row[1] for row in proj_rows if row[0]}
        
        # Recently indexed
        recent_rows = fetch_all(
            "SELECT path, last_modified FROM file_index WHERE indexed = 1 ORDER BY last_modified DESC LIMIT 10"
        )
        
        return {
            "total_indexed": total,
            "by_file_type": by_type,
            "by_project": by_project,
            "recent_files": [
                {"path": r[0], "last_modified": str(r[1]) if r[1] else ""}
                for r in recent_rows
            ],
        }
    finally:
        conn.close()