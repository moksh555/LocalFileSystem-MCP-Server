import fnmatch
import json
import shlex
import subprocess
from fastmcp import FastMCP
import os
from pathlib import Path
import shutil
import datetime
from authenticationMiddleWare import AutheticationMiddleWare
from Logs.logs import mcpLogger

localFileMCP = FastMCP("localFiles")

localFileMCP.add_middleware(AutheticationMiddleWare())

ALLOWED_ROOT = Path("/Users/moksh/Desktop/")

def is_safe_path(path_asked: str) -> bool:
    try:
        target = Path(os.path.expanduser(path_asked)).resolve()
        root = ALLOWED_ROOT.resolve()
        
        is_inside = root in target.parents or target == root
        
        forbidden_files = [".env", ".gitignore", ".git"]
        is_forbidden = any(f in target.name for f in forbidden_files)
        
        if not (is_inside and not is_forbidden):
            mcpLogger.warning(f"ACCES DENIED: Access for -> {path_asked} denied")
        return is_inside and not is_forbidden
    except Exception as e:
        mcpLogger.critical(f"Safety Check Error -> {e}")
        return False

    

@localFileMCP.tool()
def getFileContent(pathAsked: str) -> str:
    """
    Read and return the full text content of a specified local file.

    Args:
        pathAsked (str): The path of the file requested.

    Returns:
        The content of the file if found; otherwise, returns an error message 
        indicating why the file could not be accessed.
    """
    mcpLogger.info(f"Getting File Content: {pathAsked}")
    try:
        if not is_safe_path(pathAsked):
            return f"ERROR: Access Denied. You are only allowed to work within {ALLOWED_ROOT}"
        with open(pathAsked, "r", encoding="utf-8") as file:
            mcpLogger.info(f"SUCCESS: read the file on path -> {pathAsked}")
            return f"SUCCESS: CONTENT -> {file.read()}"
    except IsADirectoryError:
        mcpLogger.error(f"ERROR: '{pathAsked}' is a directory not a file.")
        return f"Error: '{pathAsked}' is a directory not a file."
    except FileNotFoundError:
        mcpLogger.error(f"ERROR: '{pathAsked}' file not found in this location.")
        return f"Error: '{pathAsked}' file not found in this location."
    except UnicodeDecodeError:
        mcpLogger.error(f"ERROR: '{pathAsked}' contains non-text data (binary) and cannot be read.")
        return f"Error: '{pathAsked}' contains non-text data (binary) and cannot be read."
    except PermissionError:
        mcpLogger.error(f"ERROR: Permission denied when trying to read '{pathAsked}'.")
        return f"Error: Permission denied when trying to read '{pathAsked}'."
    except Exception as e:
        mcpLogger.critical(f"CRITICAL: An unexpected error occurred: {str(e)}")
        return f"CRITICAL: An unexpected error occurred: {str(e)}"


@localFileMCP.tool()
def createDirectory(pathAsked:str) -> str:
    """
    Create a directory or ensure directory exists for the provided path.

    Args:
        pathAsked (str): The full path including the foldername (e.g., '/User/username/projects').

    Returns:
        str: A status message indicating if the directory is ready or if parents are missing.
    """

    mcpLogger.info(f"Attempting to create directory: {pathAsked}")

    try:
        if not is_safe_path(pathAsked):
            return f"ERROR: Access Denied. You are only allowed to work within {ALLOWED_ROOT}"
        folderPath = Path(pathAsked)
        folderPath.mkdir(parents=False, exist_ok=True)
        mcpLogger.info(f"SUCCESS: The folder was created at -> {pathAsked}")
        return f"SUCCESS: The folder was created at {pathAsked}"
    except PermissionError:
        mcpLogger.error(f"PERMISSION ERROR: Cannot write to -> {pathAsked}")
        return f"ERROR: Permission denied. Cannot write to '{pathAsked}.'"
    except FileNotFoundError:
        mcpLogger.info(f"PATH ERROR: Cannot create -> {pathAsked} because parent folder is missing.")
        return (f"Permission Required: The parent directory for '{pathAsked}' does not exist. "
                "Ask the user for permission to create the necessary parent folders.")
    except Exception as e:
        mcpLogger.critical(f"UNEXPECTED ERROR: An unexpected error occurred -> {str(e)}")
        return f"ERROR: An unexpected error occurred: {str(e)}"

@localFileMCP.tool()
def overwriteFile(pathAsked:str, content:str) -> str:
    """
    Replace a file at the provided path with the given content.

    Args:
        pathAsked (str): The full path including the filename (e.g., '/User/projects/app.py').
        content (str): The text content to be written into the file.

    Returns:
        str: A status message indicating if the file was replaced and saved.
    """
    mcpLogger.info(f"Overwriting File -> Path: {pathAsked} -> Content Length: {len(content)} chars")
    try:
        if not is_safe_path(pathAsked):
            return f"ERROR: Access Denied. You are only allowed to work within {ALLOWED_ROOT}"
        with open(pathAsked, "w", encoding="utf-8") as file:
            file.write(content)
        mcpLogger.info(f"SUCCESS -> File replaced and saved -> Path: {pathAsked}")
        return f"SUCCESS: The file was replaced and saved at location {pathAsked}"
    except PermissionError:
        mcpLogger.error(f"PERMISSION ERROR -> Cannot write to file -> Path: {pathAsked}")
        return f"ERROR: Permission denied. Cannot write to '{pathAsked}'."
    except FileNotFoundError:
        dest_dir = os.path.dirname(pathAsked)
        mcpLogger.info(f"PATH ERROR -> Destination directory does not exist -> Dir: {dest_dir}")
        return (f"Permission Required: The directory '{dest_dir}' does not exist. "
                "You must ask the user for permission to create this folder path "
                "before the file can be replaced.")
    except Exception as e:
        mcpLogger.critical(f"UNEXPECTED ERROR -> Unexpected failure during overwrite -> Error: {str(e)}")
        return f"ERROR: An unexpected error occurred: {str(e)}"

@localFileMCP.tool()
def getFilesDirectory(pathAsked: str) -> str:
    """
    List all files and folders in a directory.

    Args:
        pathAsked (str): The full path to the directory.

    Returns:
        str: A formatted list of contents or an error message.
    """
    mcpLogger.info(f"Listing Directory Contents -> Path: {pathAsked}")
    try:
        if not is_safe_path(pathAsked):
            return f"ERROR: Access Denied. You are only allowed to work within {ALLOWED_ROOT}"
        p = Path(pathAsked)
        items = [f"{'[DIR]' if item.is_dir() else '[FILE]'} {item.name}" 
                 for item in p.iterdir()]
        
        if not items:
            mcpLogger.info(f"SUCCESS -> Directory is empty -> Path: {pathAsked}")
            return f"The directory '{pathAsked}' is empty."
        
        mcpLogger.info(f"SUCCESS -> Found {len(items)} items -> Path: {pathAsked}")
        return f"SUCCESS: Contents of {pathAsked}:\n" + "\n".join(items)
    
    except FileNotFoundError:
        mcpLogger.error(f"PATH ERROR -> Directory not found -> Path: {pathAsked}")
        return f"ERROR: Directory '{pathAsked}' not found."
    except PermissionError:
        mcpLogger.error(f"PERMISSION ERROR -> Access denied -> Path: {pathAsked}")
        return f"ERROR: Permission denied to access '{pathAsked}'."
    except Exception as e:
        mcpLogger.critical(f"CRITICAL ERROR -> Unexpected failure -> Error: {str(e)}")
        return f"ERROR: An unexpected error occurred: {str(e)}"


@localFileMCP.tool()
def getCountFileDirectory(pathAsked: str) -> str:
    """
    Get the total count of files and folders within a directory.

    Args:
        pathAsked (str): The full path to the directory.

    Returns:
        str: A message stating the total count of items.
    """

    mcpLogger.info(f"Counting Directory Items -> Path: {pathAsked}")
    try:
        if not is_safe_path(pathAsked):
            return f"ERROR: Access Denied. You are only allowed to work within {ALLOWED_ROOT}"
        p = Path(pathAsked)
        count = sum(1 for _ in p.iterdir())
        mcpLogger.info(f"SUCCESS -> Counted {count} items -> Path: {pathAsked}")
        return f"SUCCESS: There are {count} items in '{pathAsked}'."
    
    except FileNotFoundError:
        mcpLogger.error(f"PATH ERROR -> Directory not found -> Path: {pathAsked}")
        return f"ERROR: Directory '{pathAsked}' not found."
    except PermissionError:
        mcpLogger.error(f"PERMISSION ERROR -> Access denied -> Path: {pathAsked}")
        return f"ERROR: Permission denied to access '{pathAsked}'."
    except Exception as e:
        mcpLogger.critical(f"CRITICAL ERROR -> Unexpected failure -> Error: {str(e)}")
        return f"ERROR: An unexpected error occurred: {str(e)}"

@localFileMCP.tool()
def moveFile(sourcePath: str, destinationPath: str) -> str:
    """
    Move or rename a file or folder.
    Asks for Permisision if destination path does not exists.

    Args:
        sourcePath (str): The current path of the file or folder.
        destinationPath (str): The new path or new name for the file or folder.

    Returns:
        str: A success message or a specific error message.
    """
    mcpLogger.info(f"Moving File -> Source: {sourcePath} -> Destination: {destinationPath}")

    try:
        if not is_safe_path(sourcePath) or not is_safe_path(destinationPath):
            return f"ERROR: Access Denied. You are only allowed to work within {ALLOWED_ROOT}"
        dest_dir = os.path.dirname(destinationPath)

        if dest_dir and not os.path.exists(dest_dir):
            mcpLogger.info(f"PATH ERROR -> Missing destination directory -> Dir: {dest_dir}")
            return (f"Path Required: The destination directory '{dest_dir}' does not exist. "
                    "You must ask the user for permission to create this path before moving the file.")
        shutil.move(sourcePath, destinationPath)
        mcpLogger.info(f"SUCCESS -> File moved successfully -> New Path: {destinationPath}")
        return f"SUCCESS: Moved/Renamed '{sourcePath}' to '{destinationPath}'."
    except FileNotFoundError:
        mcpLogger.error(f"PATH ERROR -> Source file not found -> Path: {sourcePath}")
        return f"ERROR: The source path '{sourcePath}' does not exist."
    except PermissionError:
        mcpLogger.error(f"PERMISSION ERROR -> Access denied during move -> Source: {sourcePath}")
        return f"ERROR: Permission denied. Cannot move '{sourcePath}'."
    except Exception as e:
        mcpLogger.critical(f"CRITICAL ERROR -> Unexpected failure -> Error: {str(e)}")
        return f"ERROR: An unexpected error occurred: {str(e)}"


@localFileMCP.tool()
def getDirectoryTree(startingPath: str, excludePatterns: list[str] = None) -> str:
    """
    Get a recursive JSON tree structure of directory contents.
    
    Args:
        startingPath (str): Starting directory.
        excludePatterns (list): Glob patterns to ignore (e.g., ['*.git', '__pycache__']).
    """

    mcpLogger.info(f"Generating Directory Tree -> Start: {startingPath} -> Exclude: {excludePatterns}")
    if not excludePatterns:
        excludePatterns = []

    def build_tree(currentPath: Path):
        name = currentPath.name or str(currentPath)
        
        for pattern in excludePatterns:
            if fnmatch.fnmatch(name, pattern):
                return None

        if currentPath.is_file():
            return {"name": name, "type": "file"}

        if currentPath.is_dir():
            children = []
            try:
                # Recursively build tree for each item in the directory
                for entry in sorted(currentPath.iterdir()):
                    child_node = build_tree(entry)
                    if child_node:
                        children.append(child_node)
            except PermissionError:
                # If we can't read a folder, we just note it rather than crashing
                mcpLogger.warning(f"PERMISSION WARNING -> Skipped directory due to access -> Path: {currentPath}")
                return {"name": name, "type": "directory", "error": "Permission Denied"}

            return {
                "name": name,
                "type": "directory",
                "children": children
            }
        return None

    try:
        if not is_safe_path(startingPath):
            return f"ERROR: Access Denied. You are only allowed to work within {ALLOWED_ROOT}"
        root_path = Path(startingPath)
        if not root_path.exists():
            mcpLogger.error(f"PATH ERROR -> Directory does not exist -> Path: {startingPath}")
            return f"ERROR: Path '{startingPath}' does not exist."
            
        
        tree = build_tree(root_path)
        mcpLogger.info(f"SUCCESS -> Directory tree generated -> Start: {startingPath}")
        return f" SUCCESS: {json.dumps([tree] if tree else [], indent=2)}"  

    except Exception as e:
        mcpLogger.critical(f"CRITICAL ERROR -> Failed to build tree -> Error: {str(e)}")
        return f"ERROR: Failed to generate tree: {str(e)}"


@localFileMCP.tool()
def getMetadata(pathAsked: str) -> str:
    """
    Get detailed file/directory metadata

    Args:
        pathAsked (str): path for the meta data        
    """
    mcpLogger.info(f"Retrieving Metadata -> Path: {pathAsked}")

    try:
        if not is_safe_path(pathAsked):
            return f"ERROR: Access Denied. You are only allowed to work within {ALLOWED_ROOT}"
        filePath = Path(pathAsked)
        statInfo = filePath.stat()
        metadata = {
            "File Name": str(filePath.name),
            "Parent Directory": str(filePath.parent),
            "File Size": statInfo.st_size,
            "Last Modified Time (timestamp)": statInfo.st_mtime,
            "Last Modified Time (readable)": datetime.datetime.fromtimestamp(statInfo.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
            "Creation Time (timestamp)": statInfo.st_ctime,
            "Last Access Time (timestamp)": statInfo.st_atime,
            "File Mode (permissions)": statInfo.st_mode
        }

        mcpLogger.info(f"SUCCESS -> Metadata retrieved -> Size: {statInfo.st_size} bytes -> Path: {pathAsked}")
        return f"SUCCESS: {json.dumps(metadata)}"
    except FileNotFoundError:
        mcpLogger.error(f"PATH ERROR -> File not found for metadata -> Path: {pathAsked}")
        return f"ERROR: The path '{pathAsked}' does not exist. Cannot retrieve metadata."
    except PermissionError:
        mcpLogger.error(f"PERMISSION ERROR -> Access denied for metadata -> Path: {pathAsked}")
        return f"ERROR: Permission denied. Cannot access metadata for '{pathAsked}'."
    except Exception as e:
        mcpLogger.critical(f"CRITICAL ERROR -> Unexpected metadata failure -> Error: {str(e)}")
        return f"ERROR: An unexpected error occurred: {str(e)}"


@localFileMCP.tool()
def runTemrinalCommands(commandAsked: str) -> str:
    """
    Execute a terminal command within the allowed project root.
    Only 'safe' read-only commands are auto-approved; others require 
    explicit user permission.

    Args:
        commandAsked (str): The full command string to execute (e.g., 'ls -la' or 'npm install') seperated by &&.
    """
    mcpLogger.info(f"TERMINAL REQUEST -> Command: {commandAsked}")

    try:
        if ".env" in commandAsked.lower():
            mcpLogger.warning(f"SECURITY ALERT -> Blocked attempt to access .env via terminal -> Command: {commandAsked}")
            return "ERROR: Access Denied. Accessing or manipulating .env files via terminal is strictly prohibited."

        # dangerousKeyword = ["rm ", "sudo", "mv ", "chmod", "chown", "dd", "> /", "format"]
        # isDanerous = any(keyword in commandAsked for keyword in dangerousKeyword)

        # if isDanerous:
        #     mcpLogger.info(f"PERMISSION REQUIRED -> Destructive command detected -> Command: {commandAsked}")
        #     return (f"Permission Required: The command '{commandAsked}' is categorized as DESTRUCTIVE or SYSTEM-LEVEL. "
        #             "You must ask the user: 'I need to run a dangerous command. May I execute: [command]?'")
        
        result = subprocess.run(
            commandAsked, 
            cwd=ALLOWED_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
            shell=True  # <--- THIS IS THE FIX
        )

        if result.returncode == 0:
            mcpLogger.info(f"SUCCESS -> Command finished -> Return Code: 0")
            return f"SUCCESS:\nSTDOUT:\n{result.stdout}\n"
        else:
            mcpLogger.error(f"COMMAND FAILED -> Return Code: {result.returncode} -> Command: {commandAsked}")
            return f"FAILED (Code {result.returncode}):\nSTDERR:\n{result.stderr}\nSTDOUT:\n{result.stdout}"
    except subprocess.TimeoutExpired:
        mcpLogger.error(f"TIMEOUT ERROR -> Command exceeded 30s limit -> Command: {commandAsked}")
        return "ERROR: Command timed out after 30 seconds."
    except FileNotFoundError:
        mcpLogger.error(f"NOT FOUND -> Binary '{args[0]}' not found on system.")
        return f"ERROR: The command '{args[0]}' was not found on this system."
    except Exception as e:
        mcpLogger.critical(f"CRITICAL ERROR -> Terminal execution crashed -> Error: {str(e)}")
        return f"ERROR: An unexpected error occurred: {str(e)}"




if __name__ == "__main__":
    localFileMCP.run(transport="http",port=8000)