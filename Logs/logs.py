import logging

MCP_FILE_PATH = "./Logs/mcpLogs.log"

#MCP LOGGER 
mcpLogger = logging.getLogger("mcp_logger")
mcpLogger.setLevel(logging.INFO)
format = logging.Formatter('%(asctime)s - %(name)s - [%(funcName)s] - %(levelname)s - %(message)s')


## Setting up FileHandler for MCP Logger
mcpFileHandler = logging.FileHandler(MCP_FILE_PATH)
mcpFileHandler.setLevel(logging.INFO)
mcpFileHandler.setFormatter(format) # FIXED: Added the formatter here!
mcpLogger.addHandler(mcpFileHandler)