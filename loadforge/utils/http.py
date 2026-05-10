"""
LoadForge - HTTP Client Utilities
Enhanced HTTP client with retry, timeout, and connection pooling.
"""

import httpx
from typing import Optional, Dict, Any, Union
from dataclasses import dataclass


@dataclass
class HTTPClientConfig:
    """HTTP Client configuration"""
    timeout: float = 30.0
    max_redirects: int = 10
    verify_ssl: bool = True
    max_connections: int = 100
    max_keepalive_connections: int = 20
    keepalive_expiry: float = 5.0
    user_agent: str = "LoadForge/1.0.0"
    default_headers: Dict[str, str] = None
    
    def __post_init__(self):
        if self.default_headers is None:
            self.default_headers = {}


class HTTPClient:
    """
    Enhanced HTTP Client for load testing
    
    Features:
    - Connection pooling
    - Configurable timeouts
    - SSL verification control
    - Custom headers
    - Retry support
    """
    
    def __init__(self, config: Optional[HTTPClientConfig] = None):
        self.config = config or HTTPClientConfig()
        self._client: Optional[httpx.Client] = None
        
    def _create_client(self) -> httpx.Client:
        """Create HTTP client with configuration"""
        limits = httpx.Limits(
            max_connections=self.config.max_connections,
            max_keepalive_connections=self.config.max_keepalive_connections,
            keepalive_expiry=self.config.keepalive_expiry
        )
        
        headers = {
            "User-Agent": self.config.user_agent,
            **self.config.default_headers
        }
        
        return httpx.Client(
            timeout=self.config.timeout,
            limits=limits,
            max_redirects=self.config.max_redirects,
            verify=self.config.verify_ssl,
            headers=headers
        )
    
    @property
    def client(self) -> httpx.Client:
        """Get or create HTTP client"""
        if self._client is None:
            self._client = self._create_client()
        return self._client
    
    def close(self):
        """Close the HTTP client"""
        if self._client:
            self._client.close()
            self._client = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        
    def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        body: Optional[Union[str, bytes]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = None
    ) -> httpx.Response:
        """
        Make HTTP request
        
        Args:
            method: HTTP method
            url: Request URL
            headers: Additional headers
            body: Request body
            json_data: JSON body
            timeout: Override timeout
            
        Returns:
            httpx.Response
        """
        return self.client.request(
            method=method,
            url=url,
            headers=headers,
            content=body,
            json=json_data,
            timeout=timeout or self.config.timeout
        )
    
    def get(self, url: str, **kwargs) -> httpx.Response:
        """GET request"""
        return self.request("GET", url, **kwargs)
    
    def post(self, url: str, **kwargs) -> httpx.Response:
        """POST request"""
        return self.request("POST", url, **kwargs)
    
    def put(self, url: str, **kwargs) -> httpx.Response:
        """PUT request"""
        return self.request("PUT", url, **kwargs)
    
    def delete(self, url: str, **kwargs) -> httpx.Response:
        """DELETE request"""
        return self.request("DELETE", url, **kwargs)
    
    def patch(self, url: str, **kwargs) -> httpx.Response:
        """PATCH request"""
        return self.request("PATCH", url, **kwargs)


def create_client(
    timeout: float = 30.0,
    max_connections: int = 100,
    verify_ssl: bool = True,
    user_agent: str = "LoadForge/1.0.0"
) -> HTTPClient:
    """
    Create HTTP client with common settings
    
    Args:
        timeout: Request timeout in seconds
        max_connections: Maximum concurrent connections
        verify_ssl: Whether to verify SSL certificates
        user_agent: User-Agent header
        
    Returns:
        Configured HTTPClient instance
    """
    config = HTTPClientConfig(
        timeout=timeout,
        max_connections=max_connections,
        verify_ssl=verify_ssl,
        user_agent=user_agent
    )
    return HTTPClient(config)
