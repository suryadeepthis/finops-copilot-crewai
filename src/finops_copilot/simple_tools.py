# src/finops_copilot/simple_tools.py
from typing import List
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from pathlib import Path

class DirectorySearchInput(BaseModel):
    directory: str = Field(..., description="Directory path")
    query: str = Field(..., description="Case-insensitive text to search for")

class DirectorySearchTool(BaseTool):
    name: str = "directory_search"
    description: str = "Search files in a directory for a text query (case-insensitive)."
    args_schema: type[BaseModel] = DirectorySearchInput

    def _run(self, directory: str, query: str) -> str:
        root = Path(directory)
        q = query.lower().strip()
        hits: List[str] = []
        for p in root.rglob("*"):
            if p.is_file() and p.suffix.lower() in {".md", ".txt", ".json"}:
                try:
                    txt = p.read_text(encoding="utf-8", errors="ignore")
                    if q in txt.lower():
                        hits.append(str(p))
                except Exception:
                    pass
        return "\n".join(hits) if hits else ""

class DirectoryReadInput(BaseModel):
    directory: str = Field(..., description="Directory path")

class DirectoryReadTool(BaseTool):
    name: str = "directory_read"
    description: str = "List file names in a directory (non-recursive)."
    args_schema: type[BaseModel] = DirectoryReadInput

    def _run(self, directory: str) -> str:
        root = Path(directory)
        files = [str(p) for p in root.glob("*") if p.is_file()]
        return "\n".join(files)

class FileReadInput(BaseModel):
    path: str = Field(..., description="File to read")

class FileReadTool(BaseTool):
    name: str = "file_read"
    description: str = "Read a file and return its text."
    args_schema: type[BaseModel] = FileReadInput
    
    def _run(self, path: str) -> str:
        return Path(path).read_text(encoding="utf-8", errors="ignore")
