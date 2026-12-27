"""Personal AI OS - File Index Routes"""

from fastapi import APIRouter, Body, HTTPException
from starlette import status
import os
from typing import Optional

from app.database import (
    detect_file_type,
    read_file_content,
    index_file,
    rebuild_file_fts,
    search_files,
    get_indexing_statistics,
    should_exclude,
    get_project_files,
    EXCLUDED_PATTERNS,
)
from app.database import create_tables, fetch_one, fetch_all, execute
from app.config import settings
from pydantic import BaseModel

router = APIRouter(tags=["file_index"])


class AddDirectoryRequest(BaseModel):
    directory: str


@router.get("/list")
async def list_indexed_files(
    project: Optional[str] = None,
    file_type: Optional[str] = None,
):
    """List indexed files with optional filters."""
    try:
        query = "SELECT * FROM file_index WHERE indexed = 1"
        params = []
        
        if project:
            query += " AND project = ?"
            params.append(project)
        
        if file_type:
            query += " AND file_type = ?"
            params.append(file_type)
        
        rows = fetch_all(query, params)
        files = []
        for row in rows:
            files.append({
                "id": row[0],
                "path": row[1],
                "content": row[2] if len(row) > 2 else "",
                "file_type": row[3] if len(row) > 3 else "",
                "last_modified": str(row[4]) if len(row) > 4 else "",
                "project": row[5] if len(row) > 5 else "",
                "indexed": row[6] if len(row) > 6 else 1,
            })
        
        return {"files": files, "count": len(files)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def indexing_statistics():
    """Get indexing statistics."""
    try:
        return get_indexing_statistics()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/rebuild-fts")
async def rebuild_full_text_search():
    """Rebuild the full-text search index."""
    try:
        rebuild_file_fts()
        return {
            "status": "completed",
            "message": "FTS index rebuilt successfully",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/index-directory")
async def index_directory(
    directory: str = Body(...),
    project_name: str = Body(default=""),
):
    """Index all files in a directory."""
    try:
        abs_path = os.path.abspath(directory)
        
        if not os.path.isdir(abs_path):
            raise HTTPException(
                status_code=400,
                detail=f"Directory not found: {abs_path}",
            )
        
        # Get files in directory
        files = get_project_files(abs_path)
        
        indexed_count = 0
        skipped_count = 0
        
        for filepath in files:
            result = index_file(filepath, project_name)
            if result and result.get("indexed"):
                indexed_count += 1
            else:
                skipped_count += 1
        
        # Rebuild FTS index after batch indexing
        try:
            rebuild_file_fts()
        except Exception:
            pass
        
        return {
            "status": "completed",
            "directory": abs_path,
            "indexed_count": indexed_count,
            "skipped_count": skipped_count,
            "total_files": indexed_count + skipped_count,
            "project": project_name if project_name else os.path.basename(abs_path),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search")
async def search_files_endpoint(
    request: dict = Body(...),
):
    """Search indexed files by content."""
    try:
        query = request.get("query", "")
        file_type = request.get("file_type")
        project = request.get("project")
        result = search_files(query, file_type, project)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/add-approved-directory")
async def add_approved_directory(
    request: AddDirectoryRequest,
):
    """Add a directory to approved indexing locations."""
    try:
        abs_path = os.path.abspath(request.directory)
        
        if not os.path.isdir(abs_path):
            raise HTTPException(
                status_code=400,
                detail=f"Directory not found: {abs_path}",
            )
        
        # Record the approved directory in a simple way
        # We'll use the projects table to track approved locations
        project_name = os.path.basename(abs_path)
        
        # Check if project already exists
        project_exists = fetch_one(
            "SELECT id FROM projects WHERE path = ?",
            (abs_path,)
        )
        
        if not project_exists:
            execute(
                """INSERT INTO projects (name, description, path, created_at, updated_at)
                   VALUES (?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)""",
                (project_name, f"Approved indexing directory: {abs_path}", abs_path),
            )
        
        # Index the directory
        result = await index_directory(abs_path, project_name)
        
        return {
            "status": "approved",
            "directory": abs_path,
            "project": project_name,
            "indexed_files": result.get("indexed_count", 0),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/remove-approved-directory")
async def remove_approved_directory(
    directory: str = Body(...),
):
    """Remove a directory from approved indexing locations."""
    try:
        abs_path = os.path.abspath(directory)
        
        # Remove associated project and files
        execute("DELETE FROM projects WHERE path = ?", (abs_path,))
        
        # Mark files as not indexed or remove them
        execute(
            "UPDATE file_index SET indexed = 0 WHERE path LIKE ?",
            (f"%{abs_path}%",)
        )
        
        # Rebuild FTS index
        try:
            rebuild_file_fts()
        except Exception:
            pass
        
        return {
            "status": "removed",
            "directory": abs_path,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/types")
async def supported_file_types():
    """List supported file types."""
    return {
        "supported_types": [
            "txt",
            "md",
            "pdf",
            "json",
            "py",
            "js",
            "ts",
            "html",
            "css",
            "yaml",
            "toml",
            "cfg",
            "ini",
            "xml",
        ],
        "descriptions": {
            "txt": "Plain text files",
            "md": "Markdown documents",
            "pdf": "PDF documents",
            "json": "JSON data files",
            "py": "Python source files",
            "js": "JavaScript source files",
            "ts": "TypeScript source files",
            "html": "HTML documents",
            "css": "CSS stylesheets",
            "yaml": "YAML configuration files",
            "toml": "TOML configuration files",
            "cfg": "Configuration files",
            "ini": "INI configuration files",
            "xml": "XML documents",
        },
    }


@router.get("/exclude-patterns")
async def get_exclude_patterns():
    """Get current exclude patterns."""
    return {
        "exclude_patterns": EXCLUDED_PATTERNS,
    }


@router.post("/exclude-patterns")
async def add_exclude_pattern(
    pattern: str = Body(...),
):
    """Add a new exclude pattern."""
    try:
        if pattern not in EXCLUDED_PATTERNS:
            EXCLUDED_PATTERNS.append(pattern)
        return {"status": "added", "pattern": pattern}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))