"""
LoadForge - HTTP Load Testing Engine
A high-performance, concurrent HTTP load testing engine with real-time statistics.
"""

import asyncio
import time
import statistics
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any, Callable
from enum import Enum
import httpx
from concurrent.futures import ThreadPoolExecutor
import threading


class HttpMethod(Enum):
    """HTTP Methods supported by LoadForge"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"


@dataclass
class RequestConfig:
    """Configuration for a single request"""
    url: str
    method: HttpMethod = HttpMethod.GET
    headers: Dict[str, str] = field(default_factory=dict)
    body: Optional[str] = None
    json_data: Optional[Dict[str, Any]] = None
    timeout: float = 30.0
    follow_redirects: bool = True


@dataclass
class RequestResult:
    """Result of a single HTTP request"""
    success: bool
    status_code: Optional[int] = None
    response_time_ms: float = 0.0
    response_size_bytes: int = 0
    error_message: Optional[str] = None
    timestamp: float = field(default_factory=time.time)
    headers: Dict[str, str] = field(default_factory=dict)


@dataclass
class LoadTestConfig:
    """Configuration for load test"""
    request_config: RequestConfig
    total_requests: int = 100
    concurrency: int = 10
    ramp_up_seconds: float = 0.0
    timeout_seconds: float = 30.0
    stop_on_error: bool = False
    assertions: List[Callable[[RequestResult], bool]] = field(default_factory=list)


class LoadEngine:
    """
    High-performance HTTP Load Testing Engine
    
    Features:
    - Concurrent request execution
    - Real-time statistics collection
    - Progressive ramp-up support
    - Configurable timeouts and error handling
    - Assertion-based testing
    """
    
    def __init__(self, config: LoadTestConfig):
        self.config = config
        self.results: List[RequestResult] = []
        self._stop_flag = threading.Event()
        self._lock = threading.Lock()
        self._completed_count = 0
        self._start_time: Optional[float] = None
        
    def _make_request(self, client: httpx.Client) -> RequestResult:
        """Execute a single HTTP request"""
        req_config = self.config.request_config
        start_time = time.time()
        
        try:
            response = client.request(
                method=req_config.method.value,
                url=req_config.url,
                headers=req_config.headers,
                content=req_config.body,
                json=req_config.json_data,
                timeout=req_config.timeout,
                follow_redirects=req_config.follow_redirects
            )
            
            elapsed_ms = (time.time() - start_time) * 1000
            
            result = RequestResult(
                success=response.status_code < 400,
                status_code=response.status_code,
                response_time_ms=elapsed_ms,
                response_size_bytes=len(response.content),
                headers=dict(response.headers)
            )
            
            # Run assertions
            if self.config.assertions:
                for assertion in self.config.assertions:
                    if not assertion(result):
                        result.success = False
                        result.error_message = "Assertion failed"
                        
        except httpx.TimeoutException:
            elapsed_ms = (time.time() - start_time) * 1000
            result = RequestResult(
                success=False,
                response_time_ms=elapsed_ms,
                error_message="Request timeout"
            )
        except httpx.RequestError as e:
            elapsed_ms = (time.time() - start_time) * 1000
            result = RequestResult(
                success=False,
                response_time_ms=elapsed_ms,
                error_message=str(e)
            )
        except Exception as e:
            elapsed_ms = (time.time() - start_time) * 1000
            result = RequestResult(
                success=False,
                response_time_ms=elapsed_ms,
                error_message=f"Unexpected error: {str(e)}"
            )
            
        return result
    
    def _worker(self, client: httpx.Client, request_count: int):
        """Worker function for concurrent execution"""
        for _ in range(request_count):
            if self._stop_flag.is_set():
                break
                
            result = self._make_request(client)
            
            with self._lock:
                self.results.append(result)
                self._completed_count += 1
                
            if self.config.stop_on_error and not result.success:
                self._stop_flag.set()
                break
    
    def run(self, progress_callback: Optional[Callable[[int, int], None]] = None) -> List[RequestResult]:
        """
        Execute the load test
        
        Args:
            progress_callback: Optional callback for progress updates (completed, total)
            
        Returns:
            List of request results
        """
        self.results = []
        self._stop_flag.clear()
        self._completed_count = 0
        self._start_time = time.time()
        
        # Calculate requests per worker
        requests_per_worker = self.config.total_requests // self.config.concurrency
        remainder = self.config.total_requests % self.config.concurrency
        
        # Create HTTP client
        client = httpx.Client(
            timeout=self.config.timeout_seconds,
            follow_redirects=self.config.request_config.follow_redirects
        )
        
        try:
            with ThreadPoolExecutor(max_workers=self.config.concurrency) as executor:
                futures = []
                
                for i in range(self.config.concurrency):
                    # Distribute remainder requests
                    worker_requests = requests_per_worker + (1 if i < remainder else 0)
                    
                    if self.config.ramp_up_seconds > 0:
                        # Stagger worker start times for ramp-up
                        delay = (self.config.ramp_up_seconds / self.config.concurrency) * i
                        time.sleep(delay)
                    
                    future = executor.submit(self._worker, client, worker_requests)
                    futures.append(future)
                
                # Monitor progress
                while not all(f.done() for f in futures):
                    if progress_callback:
                        progress_callback(self._completed_count, self.config.total_requests)
                    time.sleep(0.1)
                    
                    if self._stop_flag.is_set():
                        break
                
                # Wait for all workers to complete
                for future in futures:
                    future.result()
                    
        finally:
            client.close()
            
        return self.results
    
    def stop(self):
        """Stop the running load test"""
        self._stop_flag.set()
    
    def get_elapsed_time(self) -> float:
        """Get elapsed time in seconds"""
        if self._start_time is None:
            return 0.0
        return time.time() - self._start_time


class ProgressiveLoadEngine(LoadEngine):
    """
    Progressive Load Testing Engine
    
    Gradually increases load over time to identify breaking points
    """
    
    def __init__(self, config: LoadTestConfig, stages: List[Dict[str, int]]):
        """
        Args:
            config: Base load test configuration
            stages: List of stages, each with 'duration_seconds' and 'concurrency'
        """
        super().__init__(config)
        self.stages = stages
        
    def run_staged(self, progress_callback: Optional[Callable[[int, int, int], None]] = None) -> List[RequestResult]:
        """
        Execute staged load test
        
        Args:
            progress_callback: Optional callback (stage, completed, total)
            
        Returns:
            List of all request results
        """
        all_results = []
        
        for stage_idx, stage in enumerate(self.stages):
            if self._stop_flag.is_set():
                break
                
            # Update concurrency for this stage
            self.config.concurrency = stage['concurrency']
            duration = stage['duration_seconds']
            
            # Calculate requests for this stage based on expected throughput
            # Assume ~10 requests per second per concurrent user
            estimated_requests = duration * stage['concurrency'] * 10
            self.config.total_requests = int(estimated_requests)
            
            stage_results = self.run(
                progress_callback=lambda c, t: progress_callback(stage_idx, c, t) if progress_callback else None
            )
            all_results.extend(stage_results)
            
        return all_results
