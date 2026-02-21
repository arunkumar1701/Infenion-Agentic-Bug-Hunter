"""
MCP Client Wrapper
Provides HTTP-based access to the running MCP server via SSE/JSON-RPC.
Implements proper MCP Handshake (Initialize -> Initialized).
"""

import requests
import sseclient
import json
import threading
import time
from typing import List, Dict, Optional, Any
from .logger import logger

class MCPClient:
    """
    HTTP-based MCP Client that maintains an SSE connection and performs handshake
    """
    
    def __init__(self, base_url: str = "http://localhost:8003"):
        self.base_url = base_url
        self.session_endpoint = None
        self.request_id = 0
        self.initialized = False
        self._thread = None
        self._stop_event = threading.Event()
        self._connected_event = threading.Event()
        
        # Async response handling
        self._pending_requests = {} # id -> {event: Event, response: Dict}
        self._pending_lock = threading.Lock()
        self._id_lock = threading.Lock() # Lock for request_id increment
        
    def initialize(self):
        """Start the SSE listener and perform handshake"""
        if self.initialized:
            return
            
        logger.info(f"Connecting to MCP Server at {self.base_url}...")
        
        self._thread = threading.Thread(target=self._sse_listener, daemon=True)
        self._thread.start()
        
        # 1. Wait for SSE Connection
        if not self._connected_event.wait(timeout=5.0):
            logger.error("Timeout waiting for SSE connection.")
            return

        # 2. Perform MCP Handshake
        try:
            self._perform_handshake()
            self.initialized = True
            logger.info("MCP Client handshake complete & initialized")
        except Exception as e:
            logger.error(f"MCP Handshake failed: {e}")

    def _sse_listener(self):
        """Background thread to handle SSE connection"""
        url = f"{self.base_url}/sse"
        
        try:
            response = requests.get(url, stream=True)
            client = sseclient.SSEClient(response)
            
            for event in client.events():
                if self._stop_event.is_set():
                    break
                    
                if event.event == "endpoint":
                    self.session_endpoint = event.data
                    logger.debug(f"Discovered session endpoint: {self.session_endpoint}")
                    self._connected_event.set()
                elif event.event == "message":
                    # Handle JSON-RPC response
                    try:
                        data = json.loads(event.data)
                        req_id = data.get("id")
                        
                        if req_id is not None:
                            with self._pending_lock:
                                if req_id in self._pending_requests:
                                    self._pending_requests[req_id]["response"] = data
                                    self._pending_requests[req_id]["event"].set()
                    except Exception as e:
                        logger.error(f"Error parsing SSE message: {e}")
                    
        except Exception as e:
            logger.error(f"MCP SSE Connection Error: {e}")
            self._connected_event.clear()

    def _make_request(self, method: str, params: Optional[Dict] = None, is_notification: bool = False) -> Any:
        """Make a JSON-RPC request and wait for async response via SSE"""
        if not self.session_endpoint:
            raise ConnectionError("Not connected to MCP server")
            
        full_url = f"{self.base_url}{self.session_endpoint}"
        
        payload = {
            "jsonrpc": "2.0",
            "method": method,
        }
        
        req_id = None
        response_event = None
        
        if params is not None:
            payload["params"] = params
            
        if not is_notification:
            with self._id_lock:
                self.request_id += 1
                req_id = self.request_id
            payload["id"] = req_id
            
            # Register pending request
            response_event = threading.Event()
            with self._pending_lock:
                self._pending_requests[req_id] = {
                    "event": response_event,
                    "response": None
                }
        
        try:
            # Send POST
            response = requests.post(
                full_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            if is_notification:
                return None
                
            # Wait for SSE response
            if not response_event.wait(timeout=30.0): # 30s timeout
                raise TimeoutError(f"Timeout waiting for response to {method} (id={req_id})")
                
            with self._pending_lock:
                rpc_response = self._pending_requests.pop(req_id)["response"]
            
            if "error" in rpc_response:
                raise RuntimeError(f"RPC Error: {rpc_response['error']}")
                
            return rpc_response
            
        except Exception as e:
            logger.error(f"RPC Request Failed ({method}): {e}")
            # Cleanup
            if req_id:
                with self._pending_lock:
                    self._pending_requests.pop(req_id, None)
            raise

    def _perform_handshake(self):
        """Send initialize and initialized messages"""
        logger.info("Sending 'initialize' request...")
        
        # 1. Send Initialize Request
        init_response = self._make_request(
            method="initialize",
            params={
                "protocolVersion": "2024-11-05", # Use a recent version
                "capabilities": {
                    "sampling": {}
                },
                "clientInfo": {
                    "name": "BugHunterAgent",
                    "version": "1.0.0"
                }
            }
        )
        
        if "error" in init_response:
             raise RuntimeError(f"Initialization error: {init_response['error']}")
             
        server_info = init_response.get("result", {})
        logger.info(f"Server Initialized. Info: {server_info}")

        # 2. Send Initialized Notification
        logger.info("Sending 'notifications/initialized'...")
        self._make_request(
            method="notifications/initialized",
            params={},
            is_notification=True
        )

    def search_documents(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search using the server's 'search_documents' tool"""
        if not self.initialized:
            self.initialize()
            
        # Call the tool
        response = self._make_request(
            method="tools/call",
            params={
                "name": "search_documents",
                "arguments": {"query": query}
            }
        )
        
        if response is None:
            logger.error("MCP Tool Call returned no content (202 Accepted?)")
            return []
        
        # Parse result (Handle FastMCP structure)
        if "result" in response:
            content = response["result"].get("content", [])
            for item in content:
                if item.get("type") == "text":
                    try:
                        # Try parsing embedded JSON
                        return json.loads(item["text"])
                    except:
                        # Return raw text wrapped if list parsing fails
                        logger.warning("Could not parse JSON from tool response, returning raw.")
                        return [{"text": item["text"], "score": 0.0}]
                        
        elif "error" in response:
            logger.error(f"Tool Call Error: {response['error']}")
            
        return []

    def close(self):
        self._stop_event.set()
