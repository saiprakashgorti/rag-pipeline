
from pathlib import Path
from typing import Optional, List, Any, Dict

from src.utils.types import Document
from src.utils.text import normalize_whitespace


def load_text_file(path: Path, root: Optional[Path] = None) -> Optional[Document]:
    ''' Load a text file into a Document '''
    ext = path.suffix.lower()
    if ext != ".txt":
        return None
    
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        print(f"Error loading text file {path}: {e}")
        return None
    
    text = normalize_whitespace(text)
    
    if not text.strip():
        print(f"Empty text file {path}")
        return None
    
    doc_id = _make_doc_id(path, root)
    metadata = _make_metadata(path)
    
    return Document(id=doc_id, text=text, metadata=metadata)

def _make_doc_id(path: Path, root: Optional[Path] = None) -> str:
    ''' Make a document ID from a path '''
    if root:
        relative_path = path.relative_to(root)
        return str(relative_path).replace("\\", "/")
    return str(path).replace("\\", "/")

def _make_metadata(path: Path) -> Dict[str, Any]:
    ''' Make metadata from a path '''
    return {
        "source_path": str(path),
        "name": path.name,
        "extension": path.suffix
    }
        
def load_directory(path: Path) -> List[Document]:
    ''' Load all text files in a directory into a list of Documents '''
    documents = []
    for path in path.iterdir():        
        if path.is_file():
            document = load_text_file(path, path.parent)
            if document:
                documents.append(document)
    return documents