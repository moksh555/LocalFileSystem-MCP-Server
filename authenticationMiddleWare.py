from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.server.dependencies import get_http_headers
from fastmcp.exceptions import ToolError
import hashlib
from config import settings
import logging


logger = logging.getLogger("uvicorn")

class AutheticationMiddleWare(Middleware):
    async def on_request(self, context: MiddlewareContext, call_next):
        
        headers = get_http_headers()
        logger.info("--- Middleware Triggered! ---")
        logger.info(headers)
        auth_header = headers.get("authorization")
        if not auth_header:
            logger.info("No Auth header found - likely pre-flight or missing config")
            # For the Inspector to work, the OPTIONS request MUST return 200 OK
            return await call_next(context)

        
        
        if not auth_header:
            print("!!! REJECTED: No Authorization Header !!!")
            # For debugging, return call_next(context) here to see if it connects
            raise ToolError("Unauthorized")

        return await call_next(context)