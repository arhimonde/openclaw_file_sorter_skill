import uvicorn
import requests
import json
import logging
from fastapi import FastAPI
from pydantic import BaseModel
from file_tools import FileSorter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="OpenClaw File Sorter Skill")
file_sorter = FileSorter()

# Pydantic models for structured requests
class ListFilesRequest(BaseModel):
    subfolder_path: str = ""

class FileMetadataRequest(BaseModel):
    filename: str

class MoveFileRequest(BaseModel):
    source_filename: str
    destination_subfolder: str

class DeleteFileRequest(BaseModel):
    filename: str

@app.on_event("startup")
def register_with_openclaw():
    """
    Register the File Sorter endpoints with the OpenClaw AI Gateway.
    """
    gateway_url = "http://127.0.0.1:18789/api/skills/register"
    base_skill_url = "http://127.0.0.1:5001"
    
    tools = [
        {
            "name": "list_files",
            "description": "Lists all files and directories inside a specific subfolder of the safe directory (Downloads folder). Call this tool first to understand what files are available. Directories will have a '/' appended to their names. Pass an empty string to list the root directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "subfolder_path": {"type": "string", "description": "The path to the subfolder to list, e.g. '' for root or 'images' for an 'images' subfolder."}
                }
            },
            "webhook_url": f"{base_skill_url}/api/list_files"
        },
        {
            "name": "get_file_metadata",
            "description": "Retrieves exact metadata for a given file. This returns the extension, size in MB, creation date, and last modified date. Use this to determine how to sort a file (e.g., if it's large, or by year/extension).",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "The exact name or relative path of the file inside the safe directory."}
                },
                "required": ["filename"]
            },
            "webhook_url": f"{base_skill_url}/api/get_metadata"
        },
        {
            "name": "move_file",
            "description": "Moves a file into a specific subfolder. Use this tool to sort files based on their metadata (like extension or year). If the destination subfolder does not exist, it will be automatically created.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source_filename": {"type": "string", "description": "The current filename or relative path of the file."},
                    "destination_subfolder": {"type": "string", "description": "The subfolder name or relative path to move the file into (e.g., 'Documents/2023' or 'Images')."}
                },
                "required": ["source_filename", "destination_subfolder"]
            },
            "webhook_url": f"{base_skill_url}/api/move_file"
        },
        {
            "name": "delete_file",
            "description": "Permanently deletes a file. Use this ONLY if the user explicitly asks you to delete unneeded files, or if you identify obsolete files that should be cleaned up.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "The exact filename or relative path of the file to delete."}
                },
                "required": ["filename"]
            },
            "webhook_url": f"{base_skill_url}/api/delete_file"
        }
    ]
    
    # Register each tool automatically
    for tool in tools:
        try:
            response = requests.post(gateway_url, json=tool, timeout=5)
            response.raise_for_status()
            logger.info(f"Successfully registered tool: {tool['name']}")
        except Exception as e:
            logger.error(f"Failed to register tool {tool['name']}: {e}")

# API Endpoints
@app.post("/api/list_files")
def api_list_files(req: ListFilesRequest):
    result = file_sorter.list_files(req.subfolder_path)
    return json.loads(result)

@app.post("/api/get_metadata")
def api_get_metadata(req: FileMetadataRequest):
    result = file_sorter.get_file_metadata(req.filename)
    return json.loads(result)

@app.post("/api/move_file")
def api_move_file(req: MoveFileRequest):
    result = file_sorter.move_file(req.source_filename, req.destination_subfolder)
    return json.loads(result)

@app.post("/api/delete_file")
def api_delete_file(req: DeleteFileRequest):
    result = file_sorter.delete_file(req.filename)
    return json.loads(result)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5001)
