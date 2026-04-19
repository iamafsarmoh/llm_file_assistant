"""
fs_tools.py - File system tools for reading, writing, searching, and listing files.
Supports TXT, PDF, and DOCX formats with structured responses.
"""

import os
import glob
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

# Optional imports for PDF and DOCX support
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    from docx import Document
except ImportError:
    Document = None


def read_file(filepath: str) -> Dict[str, Any]:
    """
    Read content from a file (TXT, PDF, DOCX).
    
    Returns:
        dict: {
            "success": bool,
            "content": str (if success),
            "metadata": {"size": int, "modified": str, "extension": str},
            "error": str (if failure)
        }
    """
    result = {"success": False}
    
    if not os.path.exists(filepath):
        result["error"] = f"File not found: {filepath}"
        return result
    
    try:
        ext = Path(filepath).suffix.lower()
        content = ""
        
        if ext == ".txt":
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        
        elif ext == ".pdf":
            if PyPDF2 is None:
                raise ImportError("PyPDF2 not installed. Run: pip install PyPDF2")
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                content = "\n".join([page.extract_text() for page in reader.pages])
        
        elif ext == ".docx":
            if Document is None:
                raise ImportError("python-docx not installed. Run: pip install python-docx")
            doc = Document(filepath)
            content = "\n".join([para.text for para in doc.paragraphs])
        
        else:
            result["error"] = f"Unsupported file type: {ext}"
            return result
        
        stat = os.stat(filepath)
        result.update({
            "success": True,
            "content": content,
            "metadata": {
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "extension": ext
            }
        })
        
    except Exception as e:
        result["error"] = f"Error reading file: {str(e)}"
    
    return result


def list_files(directory: str, extension: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    List all files in a directory, optionally filtered by extension.
    
    Returns:
        list of dict: each with "name", "path", "size", "modified"
    """
    files_info = []
    
    if not os.path.isdir(directory):
        return files_info
    
    pattern = f"*{extension}" if extension else "*"
    search_path = os.path.join(directory, pattern)
    
    for filepath in glob.glob(search_path):
        if os.path.isfile(filepath):
            stat = os.stat(filepath)
            files_info.append({
                "name": os.path.basename(filepath),
                "path": filepath,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
            })
    
    return files_info


def write_file(filepath: str, content: str) -> Dict[str, Any]:
    """
    Write content to a file. Creates parent directories if needed.
    
    Returns:
        dict: {"success": bool, "path": str, "error": str (if failure)}
    """
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return {"success": True, "path": filepath}
    except Exception as e:
        return {"success": False, "error": str(e), "path": filepath}


def search_in_file(filepath: str, keyword: str) -> Dict[str, Any]:
    """
    Search for a keyword in file content (case-insensitive).
    
    Returns:
        dict: {
            "success": bool,
            "matches": [{"line_num": int, "line": str, "context": str}],
            "error": str
        }
    """
    result = {"success": False, "matches": []}
    
    # Read file first
    read_result = read_file(filepath)
    if not read_result["success"]:
        result["error"] = read_result["error"]
        return result
    
    content = read_result["content"]
    keyword_lower = keyword.lower()
    matches = []
    
    lines = content.splitlines()
    for i, line in enumerate(lines, 1):
        if keyword_lower in line.lower():
            # Get surrounding context (one line before/after)
            start = max(0, i-2)
            end = min(len(lines), i+1)
            context_lines = lines[start:end]
            context = "\n".join(context_lines)
            
            matches.append({
                "line_num": i,
                "line": line.strip(),
                "context": context
            })
    
    result["success"] = True
    result["matches"] = matches
    result["total_matches"] = len(matches)
    return result