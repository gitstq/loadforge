"""
LoadForge - Statistics Module
Real-time statistics calculation and analysis for load testing results.
"""

import statistics
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from collections import defaultdict
import time


@dataclass
class ResponseTimeDistribution:
    """Response time distribution buckets"""
    under_100ms: int = 0
    ms_100_to_250: int = 0
    ms_250_to_500: int = 0
    ms_500_to_1000: int = 0
    ms_1000_to_2500: int = 0
    over_2500ms: int = 0
    
    def to_dict(self) -> Dict[str, int]:
        return {
            "<100ms": self.under_100ms,
            "100-250ms": self.ms_100_to_250,
            "250-500ms": self.ms_250_to_500,
            "500-1000ms": self.ms_500_to_1000,
            "1000-2500ms": self.ms_1000_to_2500,
            ">2500ms": self.over_2500ms
        }


@dataclass
class StatusCodeDistribution:
    """HTTP status code distribution"""
    status_2xx: int = 0
    status_3xx: int = 0
    status_4xx: int = 0
    status_5xx: int = 0
    other: int = 0
    
    def to_dict(self) -> Dict[str, int]:
        return {
            "2xx": self.status_2xx,
            "3xx": self.status_3xx,
            "4xx": self.status_4xx,
            "5xx": self.status_5xx,
            "other": self.other
        }


@dataclass
class StatisticsResult:
    """Complete statistics result from load test"""
    # Basic metrics
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    success_rate: float = 0.0
    
    # Timing metrics
    total_duration_seconds: float = 0.0
    requests_per_second: float = 0.0
    
    # Response time statistics
    min_response_time_ms: float = 0.0
    max_response_time_ms: float = 0.0
    avg_response_time_ms: float = 0.0
    median_response_time_ms: float = 0.0
    p90_response_time_ms: float = 0.0
    p95_response_time_ms: float = 0.0
    p99_response_time_ms: float = 0.0
    std_dev_response_time_ms: float = 0.0
    
    # Data transfer
    total_bytes_received: int = 0
    bytes_per_second: float = 0.0
    avg_response_size_bytes: float = 0.0
    
    # Distributions
    response_time_distribution: ResponseTimeDistribution = field(default_factory=ResponseTimeDistribution)
    status_code_distribution: StatusCodeDistribution = field(default_factory=StatusCodeDistribution)
    
    # Error analysis
    error_types: Dict[str, int] = field(default_factory=dict)
    
    # Timing breakdown
    fastest_10_percent_avg_ms: float = 0.0
    slowest_10_percent_avg_ms: float = 0.0


class Statistics:
    """
    Statistics calculator for load test results
    
    Features:
    - Response time percentiles
    - Status code distribution
    - Error analysis
    - Throughput calculation
    """
    
    def __init__(self):
        self._results: List = []
        
    def calculate(self, results: List, duration_seconds: float) -> StatisticsResult:
        """
        Calculate comprehensive statistics from load test results
        
        Args:
            results: List of RequestResult objects
            duration_seconds: Total test duration in seconds
            
        Returns:
            StatisticsResult with all calculated metrics
        """
        if not results:
            return StatisticsResult()
            
        self._results = results
        stats = StatisticsResult()
        
        # Basic counts
        stats.total_requests = len(results)
        stats.successful_requests = sum(1 for r in results if r.success)
        stats.failed_requests = stats.total_requests - stats.successful_requests
        stats.success_rate = (stats.successful_requests / stats.total_requests) * 100 if stats.total_requests > 0 else 0
        
        # Duration and throughput
        stats.total_duration_seconds = duration_seconds
        stats.requests_per_second = stats.total_requests / duration_seconds if duration_seconds > 0 else 0
        
        # Response times
        response_times = [r.response_time_ms for r in results if r.response_time_ms > 0]
        if response_times:
            stats.min_response_time_ms = min(response_times)
            stats.max_response_time_ms = max(response_times)
            stats.avg_response_time_ms = statistics.mean(response_times)
            stats.median_response_time_ms = statistics.median(response_times)
            
            # Percentiles
            sorted_times = sorted(response_times)
            stats.p90_response_time_ms = self._percentile(sorted_times, 90)
            stats.p95_response_time_ms = self._percentile(sorted_times, 95)
            stats.p99_response_time_ms = self._percentile(sorted_times, 99)
            
            # Standard deviation
            if len(response_times) > 1:
                stats.std_dev_response_time_ms = statistics.stdev(response_times)
            
            # Fastest and slowest 10%
            ten_percent = max(1, len(sorted_times) // 10)
            fastest_10 = sorted_times[:ten_percent]
            slowest_10 = sorted_times[-ten_percent:]
            stats.fastest_10_percent_avg_ms = statistics.mean(fastest_10)
            stats.slowest_10_percent_avg_ms = statistics.mean(slowest_10)
        
        # Data transfer
        response_sizes = [r.response_size_bytes for r in results if r.response_size_bytes > 0]
        if response_sizes:
            stats.total_bytes_received = sum(response_sizes)
            stats.bytes_per_second = stats.total_bytes_received / duration_seconds if duration_seconds > 0 else 0
            stats.avg_response_size_bytes = statistics.mean(response_sizes)
        
        # Response time distribution
        stats.response_time_distribution = self._calculate_response_time_distribution(response_times)
        
        # Status code distribution
        stats.status_code_distribution = self._calculate_status_distribution(results)
        
        # Error analysis
        stats.error_types = self._analyze_errors(results)
        
        return stats
    
    def _percentile(self, sorted_data: List[float], percentile: int) -> float:
        """Calculate percentile from sorted data"""
        if not sorted_data:
            return 0.0
        index = (len(sorted_data) - 1) * percentile / 100
        lower = int(index)
        upper = lower + 1
        if upper >= len(sorted_data):
            return sorted_data[-1]
        weight = index - lower
        return sorted_data[lower] * (1 - weight) + sorted_data[upper] * weight
    
    def _calculate_response_time_distribution(self, response_times: List[float]) -> ResponseTimeDistribution:
        """Calculate response time distribution buckets"""
        dist = ResponseTimeDistribution()
        
        for rt in response_times:
            if rt < 100:
                dist.under_100ms += 1
            elif rt < 250:
                dist.ms_100_to_250 += 1
            elif rt < 500:
                dist.ms_250_to_500 += 1
            elif rt < 1000:
                dist.ms_500_to_1000 += 1
            elif rt < 2500:
                dist.ms_1000_to_2500 += 1
            else:
                dist.over_2500ms += 1
                
        return dist
    
    def _calculate_status_distribution(self, results: List) -> StatusCodeDistribution:
        """Calculate HTTP status code distribution"""
        dist = StatusCodeDistribution()
        
        for r in results:
            if r.status_code is None:
                dist.other += 1
            elif 200 <= r.status_code < 300:
                dist.status_2xx += 1
            elif 300 <= r.status_code < 400:
                dist.status_3xx += 1
            elif 400 <= r.status_code < 500:
                dist.status_4xx += 1
            elif 500 <= r.status_code < 600:
                dist.status_5xx += 1
            else:
                dist.other += 1
                
        return dist
    
    def _analyze_errors(self, results: List) -> Dict[str, int]:
        """Analyze error types from failed requests"""
        errors = defaultdict(int)
        
        for r in results:
            if not r.success and r.error_message:
                # Categorize error
                error_msg = r.error_message.lower()
                if 'timeout' in error_msg:
                    errors['Timeout'] += 1
                elif 'connection' in error_msg:
                    errors['Connection Error'] += 1
                elif 'dns' in error_msg:
                    errors['DNS Error'] += 1
                elif 'ssl' in error_msg or 'tls' in error_msg:
                    errors['SSL/TLS Error'] += 1
                elif 'assertion' in error_msg:
                    errors['Assertion Failed'] += 1
                else:
                    errors['Other'] += 1
                    
        return dict(errors)
    
    @staticmethod
    def format_bytes(bytes_count: int) -> str:
        """Format bytes to human readable string"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_count < 1024:
                return f"{bytes_count:.2f} {unit}"
            bytes_count /= 1024
        return f"{bytes_count:.2f} TB"
    
    @staticmethod
    def format_duration(seconds: float) -> str:
        """Format duration to human readable string"""
        if seconds < 60:
            return f"{seconds:.2f}s"
        minutes = int(seconds // 60)
        secs = seconds % 60
        if minutes < 60:
            return f"{minutes}m {secs:.1f}s"
        hours = minutes // 60
        minutes = minutes % 60
        return f"{hours}h {minutes}m {secs:.1f}s"
