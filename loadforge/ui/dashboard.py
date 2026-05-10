"""
LoadForge - Terminal Dashboard UI
Real-time load testing visualization with Rich TUI.
"""

import time
import threading
from typing import Optional, List, Callable
from dataclasses import dataclass

from rich.console import Console
from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn
from rich.text import Text
from rich.style import Style
from rich.align import Align
from rich import box


@dataclass
class DashboardState:
    """State for dashboard updates"""
    total_requests: int = 0
    completed_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    avg_response_time_ms: float = 0.0
    min_response_time_ms: float = 0.0
    max_response_time_ms: float = 0.0
    requests_per_second: float = 0.0
    elapsed_seconds: float = 0.0
    status: str = "Initializing..."
    is_running: bool = False


class Dashboard:
    """
    Real-time TUI Dashboard for LoadForge
    
    Features:
    - Live progress tracking
    - Response time visualization
    - Status code distribution
    - Error monitoring
    """
    
    def __init__(self, total_requests: int, title: str = "LoadForge"):
        self.console = Console()
        self.state = DashboardState(total_requests=total_requests)
        self.title = title
        self._lock = threading.Lock()
        self._start_time: Optional[float] = None
        self._response_times: List[float] = []
        
    def start(self):
        """Start the dashboard timer"""
        self._start_time = time.time()
        with self._lock:
            self.state.is_running = True
            self.state.status = "Running..."
            
    def stop(self):
        """Stop the dashboard"""
        with self._lock:
            self.state.is_running = False
            self.state.status = "Completed"
            
    def update(self, result):
        """Update dashboard with new result"""
        with self._lock:
            self.state.completed_requests += 1
            
            if result.success:
                self.state.successful_requests += 1
            else:
                self.state.failed_requests += 1
                
            if result.response_time_ms > 0:
                self._response_times.append(result.response_time_ms)
                self.state.avg_response_time_ms = sum(self._response_times) / len(self._response_times)
                self.state.min_response_time_ms = min(self._response_times)
                self.state.max_response_time_ms = max(self._response_times)
                
            if self._start_time:
                elapsed = time.time() - self._start_time
                self.state.elapsed_seconds = elapsed
                self.state.requests_per_second = self.state.completed_requests / elapsed if elapsed > 0 else 0
                
    def render(self) -> Layout:
        """Render the dashboard layout"""
        layout = Layout()
        
        layout.split(
            Layout(name="header", size=3),
            Layout(name="body", ratio=1),
            Layout(name="footer", size=3)
        )
        
        layout["body"].split_row(
            Layout(name="left", ratio=2),
            Layout(name="right", ratio=1)
        )
        
        layout["left"].split(
            Layout(name="progress", size=5),
            Layout(name="stats", ratio=1)
        )
        
        layout["right"].split(
            Layout(name="timing", ratio=1),
            Layout(name="status", ratio=1)
        )
        
        # Header
        header_text = Text()
        header_text.append("⚡ ", style="bold yellow")
        header_text.append(self.title, style="bold cyan")
        header_text.append(" - HTTP Load Testing Tool", style="dim")
        layout["header"].update(Panel(header_text, box=box.SIMPLE))
        
        with self._lock:
            state = DashboardState(
                total_requests=self.state.total_requests,
                completed_requests=self.state.completed_requests,
                successful_requests=self.state.successful_requests,
                failed_requests=self.state.failed_requests,
                avg_response_time_ms=self.state.avg_response_time_ms,
                min_response_time_ms=self.state.min_response_time_ms,
                max_response_time_ms=self.state.max_response_time_ms,
                requests_per_second=self.state.requests_per_second,
                elapsed_seconds=self.state.elapsed_seconds,
                status=self.state.status,
                is_running=self.state.is_running
            )
        
        # Progress bar
        progress = Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(bar_width=None),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn()
        )
        task = progress.add_task(
            f"[cyan]Progress: {state.completed_requests}/{state.total_requests}",
            total=state.total_requests,
            completed=state.completed_requests
        )
        layout["progress"].update(Panel(progress, title="📊 Progress", border_style="cyan"))
        
        # Stats table
        stats_table = Table(show_header=False, box=box.SIMPLE, expand=True)
        stats_table.add_column("Metric", style="cyan")
        stats_table.add_column("Value", justify="right")
        
        success_rate = (state.successful_requests / state.completed_requests * 100) if state.completed_requests > 0 else 0
        success_style = "green" if success_rate >= 95 else "yellow" if success_rate >= 80 else "red"
        
        stats_table.add_row("Total Requests", f"[bold]{state.total_requests:,}[/bold]")
        stats_table.add_row("Completed", f"[bold]{state.completed_requests:,}[/bold]")
        stats_table.add_row("Successful", f"[{success_style}]{state.successful_requests:,}[/{success_style}]")
        stats_table.add_row("Failed", f"[{'red' if state.failed_requests > 0 else 'dim'}]{state.failed_requests:,}[/]")
        stats_table.add_row("Success Rate", f"[{success_style}]{success_rate:.1f}%[/{success_style}]")
        stats_table.add_row("Requests/sec", f"[bold yellow]{state.requests_per_second:.2f}[/bold yellow]")
        
        layout["stats"].update(Panel(stats_table, title="📈 Statistics", border_style="green"))
        
        # Timing panel
        timing_table = Table(show_header=False, box=box.SIMPLE, expand=True)
        timing_table.add_column("Metric", style="magenta")
        timing_table.add_column("Value", justify="right")
        
        timing_table.add_row("Min", f"{state.min_response_time_ms:.2f}ms")
        timing_table.add_row("Max", f"{state.max_response_time_ms:.2f}ms")
        timing_table.add_row("Average", f"[bold]{state.avg_response_time_ms:.2f}ms[/bold]")
        timing_table.add_row("Elapsed", f"{state.elapsed_seconds:.2f}s")
        
        layout["timing"].update(Panel(timing_table, title="⏱️ Response Times", border_style="magenta"))
        
        # Status panel
        status_style = "green" if state.is_running else "yellow" if "Completed" in state.status else "red"
        status_text = Text()
        status_text.append("● ", style=status_style)
        status_text.append(state.status, style=f"bold {status_style}")
        
        status_info = Table(show_header=False, box=box.SIMPLE, expand=True)
        status_info.add_column("Info", style="dim")
        status_info.add_row(f"Status: {state.status}")
        status_info.add_row("")
        status_info.add_row("[dim]Press Ctrl+C to stop[/dim]")
        
        layout["status"].update(Panel(status_info, title="🔄 Status", border_style=status_style))
        
        # Footer
        footer_text = Text()
        footer_text.append("LoadForge v1.0.0", style="dim")
        footer_text.append(" | ", style="dim")
        footer_text.append("https://github.com/gitstq/loadforge", style="cyan link https://github.com/gitstq/loadforge")
        layout["footer"].update(Align.center(footer_text))
        
        return layout


def run_dashboard(
    engine,
    show_live: bool = True
):
    """
    Run load test with live dashboard
    
    Args:
        engine: LoadEngine instance
        show_live: Whether to show live updates
        
    Returns:
        List of results
    """
    console = Console()
    dashboard = Dashboard(engine.config.total_requests)
    
    def progress_callback(completed: int, total: int):
        pass  # Dashboard updates via result callback
    
    def result_callback(result):
        dashboard.update(result)
    
    dashboard.start()
    
    if show_live:
        with Live(
            dashboard.render(),
            console=console,
            refresh_per_second=4,
            screen=True
        ) as live:
            # Run load test in thread
            def run_test():
                results = engine.run()
                dashboard.stop()
                return results
            
            test_thread = threading.Thread(target=run_test)
            test_thread.start()
            
            # Update display
            while test_thread.is_alive():
                live.update(dashboard.render())
                time.sleep(0.25)
            
            test_thread.join()
            live.update(dashboard.render())
            
            # Show final state for a moment
            time.sleep(1)
            
        return engine.results
    else:
        results = engine.run()
        dashboard.stop()
        return results
