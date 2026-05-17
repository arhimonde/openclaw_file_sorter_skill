import os
import json
import datetime
import shutil
from pathlib import Path

# Safe directory pointing to the user's Downloads folder
SAFE_DIRECTORY = Path(os.path.expanduser("~/Downloads")).resolve()

class FileSorter:
    def list_files(self, subfolder_path=''):
        """
        List files in the requested subfolder within the SAFE_DIRECTORY.
        Returns a JSON list of filenames. Directories have '/' appended.
        """
        try:
            # Strip leading slashes to prevent absolute path injection overriding the base path
            safe_subfolder = str(subfolder_path).lstrip('/')
            
            # Construct the absolute target path and resolve symlinks and relative tokens (e.g. ../)
            target_path = (SAFE_DIRECTORY / safe_subfolder).resolve()
            
            # Prevent directory traversal attacks by ensuring the target path
            # is strictly inside the SAFE_DIRECTORY
            if not str(target_path).startswith(str(SAFE_DIRECTORY)):
                return json.dumps({"success": False, "error": "UNAUTHORIZED: Directory traversal attempt blocked."})
                
            if not target_path.exists():
                return json.dumps({"success": False, "error": f"Path '{safe_subfolder}' does not exist."})
                
            if not target_path.is_dir():
                return json.dumps({"success": False, "error": f"Path '{safe_subfolder}' is not a directory."})
                
            items = []
            for item in target_path.iterdir():
                # Append '/' if the item is a directory
                name = item.name + '/' if item.is_dir() else item.name
                items.append(name)
                
            # Return JSON list of filenames
            return json.dumps({"success": True, "files": items})
            
        except Exception as e:
            return json.dumps({"success": False, "error": str(e)})

    def get_file_metadata(self, filename=''):
        """
        Extract and return structural metadata about a specific file.
        """
        try:
            safe_filename = str(filename).lstrip('/')
            target_path = (SAFE_DIRECTORY / safe_filename).resolve()
            
            # Security validation
            if not str(target_path).startswith(str(SAFE_DIRECTORY)):
                return json.dumps({"success": False, "error": "UNAUTHORIZED: Directory traversal attempt blocked."})
                
            if not target_path.exists():
                return json.dumps({"success": False, "error": f"The file '{safe_filename}' does not exist. Please verify the filename."})
                
            if not target_path.is_file():
                return json.dumps({"success": False, "error": f"'{safe_filename}' is a directory, not a file."})
                
            # Extract metadata
            stat_info = target_path.stat()
            
            # Size in Megabytes
            size_mb = stat_info.st_size / (1024 * 1024)
            
            # Handle cross-platform creation time (st_birthtime on macOS/BSD)
            try:
                creation_ts = stat_info.st_birthtime
            except AttributeError:
                creation_ts = stat_info.st_ctime
                
            modified_ts = stat_info.st_mtime
            
            metadata = {
                "filename": target_path.name,
                "extension": target_path.suffix,
                "size_mb": round(size_mb, 2),
                "creation_date": datetime.datetime.fromtimestamp(creation_ts).strftime('%Y-%m-%d %H:%M:%S'),
                "last_modified_date": datetime.datetime.fromtimestamp(modified_ts).strftime('%Y-%m-%d %H:%M:%S')
            }
            
            return json.dumps({"success": True, "metadata": metadata})
            
        except Exception as e:
            return json.dumps({"success": False, "error": f"Failed to retrieve metadata: {str(e)}"})

    def move_file(self, source_filename, destination_subfolder):
        """
        Move a file to a new subfolder within SAFE_DIRECTORY.
        Creates the destination folder if it doesn't exist.
        """
        try:
            safe_source = str(source_filename).lstrip('/')
            safe_dest = str(destination_subfolder).lstrip('/')
            
            source_path = (SAFE_DIRECTORY / safe_source).resolve()
            dest_folder = (SAFE_DIRECTORY / safe_dest).resolve()
            
            # Security validations (both source and destination must be strictly inside SAFE_DIRECTORY)
            if not str(source_path).startswith(str(SAFE_DIRECTORY)) or not str(dest_folder).startswith(str(SAFE_DIRECTORY)):
                return json.dumps({"success": False, "error": "UNAUTHORIZED: Directory traversal attempt blocked."})
                
            if not source_path.exists():
                return json.dumps({"success": False, "error": f"Source file '{safe_source}' does not exist."})
                
            if not source_path.is_file():
                return json.dumps({"success": False, "error": f"'{safe_source}' is not a regular file."})
                
            # Create destination folder if needed
            if not dest_folder.exists():
                os.makedirs(dest_folder, exist_ok=True)
                
            dest_file = dest_folder / source_path.name
            
            # Move file
            shutil.move(str(source_path), str(dest_file))
            
            return json.dumps({"success": True, "message": f"Successfully moved '{safe_source}' to '{safe_dest}'."})
            
        except Exception as e:
            return json.dumps({"success": False, "error": f"Failed to move file: {str(e)}"})

    def delete_file(self, filename):
        """
        Permanently delete a file securely inside SAFE_DIRECTORY.
        """
        try:
            safe_filename = str(filename).lstrip('/')
            target_path = (SAFE_DIRECTORY / safe_filename).resolve()
            
            # Security validation
            if not str(target_path).startswith(str(SAFE_DIRECTORY)):
                return json.dumps({"success": False, "error": "UNAUTHORIZED: Directory traversal attempt blocked."})
                
            if not target_path.exists():
                return json.dumps({"success": False, "error": f"The file '{safe_filename}' does not exist."})
                
            if not target_path.is_file():
                return json.dumps({"success": False, "error": f"'{safe_filename}' is not a regular file and cannot be deleted with this tool."})
                
            # Perform deletion
            os.remove(target_path)
            
            return json.dumps({"success": True, "message": f"Successfully deleted '{safe_filename}'."})
            
        except PermissionError:
            return json.dumps({"success": False, "error": f"Permission denied: Unable to delete '{filename}'. Check file locks or permissions."})
        except Exception as e:
            return json.dumps({"success": False, "error": f"Failed to delete file: {str(e)}"})
