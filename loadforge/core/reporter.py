"""
LoadForge - Report Generator Module
Generate comprehensive test reports in multiple formats.
"""

import json
import csv
import os
from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import asdict
from pathlib import Path


class Reporter:
    """
    Report generator for load test results
    
    Supports multiple output formats:
    - JSON: Machine-readable format
    - CSV: Spreadsheet compatible
    - HTML: Visual report with charts
    - Markdown: Documentation friendly
    """
    
    def __init__(self, stats_result, test_config: Optional[Dict[str, Any]] = None):
        """
        Initialize reporter
        
        Args:
            stats_result: StatisticsResult object
            test_config: Optional test configuration details
        """
        self.stats = stats_result
        self.config = test_config or {}
        self.timestamp = datetime.now().isoformat()
        
    def to_json(self, indent: int = 2) -> str:
        """Generate JSON report"""
        report = {
            "meta": {
                "timestamp": self.timestamp,
                "tool": "LoadForge",
                "version": "1.0.0"
            },
            "config": self.config,
            "summary": {
                "total_requests": self.stats.total_requests,
                "successful_requests": self.stats.successful_requests,
                "failed_requests": self.stats.failed_requests,
                "success_rate": round(self.stats.success_rate, 2),
                "total_duration_seconds": round(self.stats.total_duration_seconds, 2),
                "requests_per_second": round(self.stats.requests_per_second, 2)
            },
            "response_times": {
                "min_ms": round(self.stats.min_response_time_ms, 2),
                "max_ms": round(self.stats.max_response_time_ms, 2),
                "avg_ms": round(self.stats.avg_response_time_ms, 2),
                "median_ms": round(self.stats.median_response_time_ms, 2),
                "p90_ms": round(self.stats.p90_response_time_ms, 2),
                "p95_ms": round(self.stats.p95_response_time_ms, 2),
                "p99_ms": round(self.stats.p99_response_time_ms, 2),
                "std_dev_ms": round(self.stats.std_dev_response_time_ms, 2)
            },
            "data_transfer": {
                "total_bytes": self.stats.total_bytes_received,
                "bytes_per_second": round(self.stats.bytes_per_second, 2),
                "avg_response_size_bytes": round(self.stats.avg_response_size_bytes, 2)
            },
            "distributions": {
                "response_time": self.stats.response_time_distribution.to_dict(),
                "status_codes": self.stats.status_code_distribution.to_dict()
            },
            "errors": self.stats.error_types
        }
        return json.dumps(report, indent=indent, ensure_ascii=False)
    
    def to_markdown(self) -> str:
        """Generate Markdown report"""
        lines = [
            "# 📊 LoadForge Test Report",
            "",
            f"**Generated:** {self.timestamp}",
            "",
            "---",
            "",
            "## 📈 Summary",
            "",
            "| Metric | Value |",
            "|--------|-------|",
            f"| Total Requests | {self.stats.total_requests:,} |",
            f"| Successful | {self.stats.successful_requests:,} ({self.stats.success_rate:.1f}%) |",
            f"| Failed | {self.stats.failed_requests:,} |",
            f"| Duration | {self.stats.total_duration_seconds:.2f}s |",
            f"| Requests/sec | {self.stats.requests_per_second:.2f} |",
            "",
            "---",
            "",
            "## ⏱️ Response Times",
            "",
            "| Metric | Value |",
            "|--------|-------|",
            f"| Min | {self.stats.min_response_time_ms:.2f}ms |",
            f"| Max | {self.stats.max_response_time_ms:.2f}ms |",
            f"| Average | {self.stats.avg_response_time_ms:.2f}ms |",
            f"| Median | {self.stats.median_response_time_ms:.2f}ms |",
            f"| P90 | {self.stats.p90_response_time_ms:.2f}ms |",
            f"| P95 | {self.stats.p95_response_time_ms:.2f}ms |",
            f"| P99 | {self.stats.p99_response_time_ms:.2f}ms |",
            f"| Std Dev | {self.stats.std_dev_response_time_ms:.2f}ms |",
            "",
            "---",
            "",
            "## 📦 Data Transfer",
            "",
            "| Metric | Value |",
            "|--------|-------|",
            f"| Total Received | {self._format_bytes(self.stats.total_bytes_received)} |",
            f"| Bytes/sec | {self._format_bytes(self.stats.bytes_per_second)}/s |",
            f"| Avg Response Size | {self._format_bytes(self.stats.avg_response_size_bytes)} |",
            "",
            "---",
            "",
            "## 📊 Response Time Distribution",
            "",
            "| Range | Count | Percentage |",
            "|-------|-------|------------|",
        ]
        
        rt_dist = self.stats.response_time_distribution.to_dict()
        total = sum(rt_dist.values())
        for range_name, count in rt_dist.items():
            pct = (count / total * 100) if total > 0 else 0
            lines.append(f"| {range_name} | {count:,} | {pct:.1f}% |")
        
        lines.extend([
            "",
            "---",
            "",
            "## 🔢 Status Code Distribution",
            "",
            "| Category | Count | Percentage |",
            "|----------|-------|------------|",
        ])
        
        sc_dist = self.stats.status_code_distribution.to_dict()
        total = sum(sc_dist.values())
        for category, count in sc_dist.items():
            pct = (count / total * 100) if total > 0 else 0
            lines.append(f"| {category} | {count:,} | {pct:.1f}% |")
        
        if self.stats.error_types:
            lines.extend([
                "",
                "---",
                "",
                "## ❌ Error Analysis",
                "",
                "| Error Type | Count |",
                "|------------|-------|",
            ])
            for error_type, count in self.stats.error_types.items():
                lines.append(f"| {error_type} | {count:,} |")
        
        lines.extend([
            "",
            "---",
            "",
            "*Generated by [LoadForge](https://github.com/gitstq/loadforge)*"
        ])
        
        return "\n".join(lines)
    
    def to_csv(self, include_raw: bool = False) -> str:
        """Generate CSV report"""
        import io
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Summary section
        writer.writerow(["LoadForge Test Report"])
        writer.writerow(["Generated", self.timestamp])
        writer.writerow([])
        
        writer.writerow(["Summary"])
        writer.writerow(["Metric", "Value"])
        writer.writerow(["Total Requests", self.stats.total_requests])
        writer.writerow(["Successful Requests", self.stats.successful_requests])
        writer.writerow(["Failed Requests", self.stats.failed_requests])
        writer.writerow(["Success Rate (%)", round(self.stats.success_rate, 2)])
        writer.writerow(["Duration (s)", round(self.stats.total_duration_seconds, 2)])
        writer.writerow(["Requests/sec", round(self.stats.requests_per_second, 2)])
        writer.writerow([])
        
        writer.writerow(["Response Times"])
        writer.writerow(["Metric", "Value (ms)"])
        writer.writerow(["Min", round(self.stats.min_response_time_ms, 2)])
        writer.writerow(["Max", round(self.stats.max_response_time_ms, 2)])
        writer.writerow(["Average", round(self.stats.avg_response_time_ms, 2)])
        writer.writerow(["Median", round(self.stats.median_response_time_ms, 2)])
        writer.writerow(["P90", round(self.stats.p90_response_time_ms, 2)])
        writer.writerow(["P95", round(self.stats.p95_response_time_ms, 2)])
        writer.writerow(["P99", round(self.stats.p99_response_time_ms, 2)])
        writer.writerow([])
        
        writer.writerow(["Response Time Distribution"])
        writer.writerow(["Range", "Count"])
        for range_name, count in self.stats.response_time_distribution.to_dict().items():
            writer.writerow([range_name, count])
        writer.writerow([])
        
        writer.writerow(["Status Code Distribution"])
        writer.writerow(["Category", "Count"])
        for category, count in self.stats.status_code_distribution.to_dict().items():
            writer.writerow([category, count])
        
        return output.getvalue()
    
    def to_html(self) -> str:
        """Generate HTML report with embedded CSS"""
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LoadForge Test Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif; background: #0d1117; color: #c9d1d9; padding: 2rem; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        h1 {{ color: #58a6ff; margin-bottom: 1rem; }}
        h2 {{ color: #8b949e; margin: 2rem 0 1rem; border-bottom: 1px solid #30363d; padding-bottom: 0.5rem; }}
        .timestamp {{ color: #8b949e; margin-bottom: 2rem; }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem; margin-bottom: 2rem; }}
        .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 1.5rem; }}
        .card-title {{ color: #8b949e; font-size: 0.875rem; margin-bottom: 0.5rem; }}
        .card-value {{ font-size: 2rem; font-weight: 600; color: #58a6ff; }}
        .card-value.success {{ color: #3fb950; }}
        .card-value.warning {{ color: #d29922; }}
        .card-value.danger {{ color: #f85149; }}
        table {{ width: 100%; border-collapse: collapse; margin: 1rem 0; }}
        th, td {{ padding: 0.75rem; text-align: left; border-bottom: 1px solid #30363d; }}
        th {{ color: #8b949e; font-weight: 600; }}
        .progress-bar {{ height: 20px; background: #21262d; border-radius: 4px; overflow: hidden; margin: 0.5rem 0; }}
        .progress-fill {{ height: 100%; background: linear-gradient(90deg, #3fb950, #58a6ff); }}
        .footer {{ margin-top: 3rem; text-align: center; color: #8b949e; font-size: 0.875rem; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 LoadForge Test Report</h1>
        <p class="timestamp">Generated: {self.timestamp}</p>
        
        <h2>📈 Summary</h2>
        <div class="grid">
            <div class="card">
                <div class="card-title">Total Requests</div>
                <div class="card-value">{self.stats.total_requests:,}</div>
            </div>
            <div class="card">
                <div class="card-title">Success Rate</div>
                <div class="card-value success">{self.stats.success_rate:.1f}%</div>
            </div>
            <div class="card">
                <div class="card-title">Requests/sec</div>
                <div class="card-value">{self.stats.requests_per_second:.2f}</div>
            </div>
            <div class="card">
                <div class="card-title">Avg Response Time</div>
                <div class="card-value">{self.stats.avg_response_time_ms:.2f}ms</div>
            </div>
        </div>
        
        <h2>⏱️ Response Times</h2>
        <table>
            <tr><th>Metric</th><th>Value</th></tr>
            <tr><td>Min</td><td>{self.stats.min_response_time_ms:.2f}ms</td></tr>
            <tr><td>Max</td><td>{self.stats.max_response_time_ms:.2f}ms</td></tr>
            <tr><td>Average</td><td>{self.stats.avg_response_time_ms:.2f}ms</td></tr>
            <tr><td>Median</td><td>{self.stats.median_response_time_ms:.2f}ms</td></tr>
            <tr><td>P90</td><td>{self.stats.p90_response_time_ms:.2f}ms</td></tr>
            <tr><td>P95</td><td>{self.stats.p95_response_time_ms:.2f}ms</td></tr>
            <tr><td>P99</td><td>{self.stats.p99_response_time_ms:.2f}ms</td></tr>
        </table>
        
        <h2>📊 Response Time Distribution</h2>
        <table>
            <tr><th>Range</th><th>Count</th><th>Percentage</th></tr>
            {self._generate_distribution_rows()}
        </table>
        
        <h2>🔢 Status Code Distribution</h2>
        <table>
            <tr><th>Category</th><th>Count</th></tr>
            {self._generate_status_rows()}
        </table>
        
        <div class="footer">
            Generated by <a href="https://github.com/gitstq/loadforge" style="color: #58a6ff;">LoadForge</a>
        </div>
    </div>
</body>
</html>"""
    
    def _format_bytes(self, bytes_count: float) -> str:
        """Format bytes to human readable"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_count < 1024:
                return f"{bytes_count:.2f} {unit}"
            bytes_count /= 1024
        return f"{bytes_count:.2f} TB"
    
    def _generate_distribution_rows(self) -> str:
        """Generate HTML rows for distribution table"""
        rows = []
        rt_dist = self.stats.response_time_distribution.to_dict()
        total = sum(rt_dist.values())
        for range_name, count in rt_dist.items():
            pct = (count / total * 100) if total > 0 else 0
            rows.append(f"<tr><td>{range_name}</td><td>{count:,}</td><td>{pct:.1f}%</td></tr>")
        return "\n".join(rows)
    
    def _generate_status_rows(self) -> str:
        """Generate HTML rows for status code table"""
        rows = []
        for category, count in self.stats.status_code_distribution.to_dict().items():
            rows.append(f"<tr><td>{category}</td><td>{count:,}</td></tr>")
        return "\n".join(rows)
    
    def save(self, filepath: str, format: str = "json") -> bool:
        """
        Save report to file
        
        Args:
            filepath: Output file path
            format: Output format (json, markdown, csv, html)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            path = Path(filepath)
            path.parent.mkdir(parents=True, exist_ok=True)
            
            content = ""
            if format == "json":
                content = self.to_json()
            elif format == "markdown" or format == "md":
                content = self.to_markdown()
            elif format == "csv":
                content = self.to_csv()
            elif format == "html":
                content = self.to_html()
            else:
                raise ValueError(f"Unsupported format: {format}")
            
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True
        except Exception as e:
            print(f"Error saving report: {e}")
            return False
