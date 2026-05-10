#!/usr/bin/env python3
"""
LoadForge - Modern HTTP Load Testing & Performance Analysis Tool

A powerful terminal-based HTTP load testing tool with real-time TUI dashboard,
comprehensive statistics, and multi-format reporting.

Usage:
    loadforge run <url> [options]
    loadforge report <results.json> [options]
    loadforge config [options]
"""

import sys
import time
import json
import click
from pathlib import Path
from typing import Optional, Dict, Any

from .core.engine import LoadEngine, LoadTestConfig, RequestConfig, HttpMethod
from .core.stats import Statistics, StatisticsResult
from .core.reporter import Reporter
from .utils.config import Config, load_config, save_config, DEFAULT_CONFIG_YAML


@click.group(invoke_without_command=True)
@click.option('--version', '-v', is_flag=True, help='Show version information')
@click.pass_context
def cli(ctx: click.Context, version: bool):
    """⚡ LoadForge - Modern HTTP Load Testing Tool"""
    if version:
        from . import __version__
        click.echo(f"LoadForge v{__version__}")
        return
    
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@cli.command()
@click.argument('url')
@click.option('--method', '-m', default='GET', help='HTTP method (GET, POST, PUT, DELETE, PATCH)')
@click.option('--requests', '-n', default=100, help='Total number of requests')
@click.option('--concurrency', '-c', default=10, help='Number of concurrent workers')
@click.option('--ramp-up', '-r', default=0.0, help='Ramp-up time in seconds')
@click.option('--timeout', '-t', default=30.0, help='Request timeout in seconds')
@click.option('--headers', '-H', multiple=True, help='Custom headers (format: "Key: Value")')
@click.option('--body', '-b', help='Request body')
@click.option('--json-body', '-j', help='JSON request body')
@click.option('--output', '-o', help='Output file for results')
@click.option('--format', '-f', 'output_format', default='json', 
              type=click.Choice(['json', 'markdown', 'csv', 'html']),
              help='Output format')
@click.option('--config-file', 'config_path', help='Configuration file path')
@click.option('--no-live', is_flag=True, help='Disable live dashboard')
@click.option('--stop-on-error', is_flag=True, help='Stop on first error')
@click.option('--verbose', is_flag=True, help='Verbose output')
def run(
    url: str,
    method: str,
    requests: int,
    concurrency: int,
    ramp_up: float,
    timeout: float,
    headers: tuple,
    body: Optional[str],
    json_body: Optional[str],
    output: Optional[str],
    output_format: str,
    config_path: Optional[str],
    no_live: bool,
    stop_on_error: bool,
    verbose: bool
):
    """
    🚀 Run a load test against the specified URL
    
    Example:
        loadforge run https://api.example.com -n 1000 -c 50
        loadforge run https://api.example.com -m POST -j '{"key": "value"}'
    """
    # Load config
    app_config = load_config(config_path)
    
    # Parse headers
    parsed_headers = {}
    for h in headers:
        if ':' in h:
            key, value = h.split(':', 1)
            parsed_headers[key.strip()] = value.strip()
    
    # Parse JSON body
    json_data = None
    if json_body:
        try:
            json_data = json.loads(json_body)
        except json.JSONDecodeError:
            click.echo(f"Error: Invalid JSON body: {json_body}", err=True)
            sys.exit(1)
    
    # Create request config
    request_config = RequestConfig(
        url=url,
        method=HttpMethod[method.upper()],
        headers=parsed_headers,
        body=body,
        json_data=json_data,
        timeout=timeout
    )
    
    # Create load test config
    test_config = LoadTestConfig(
        request_config=request_config,
        total_requests=requests,
        concurrency=concurrency,
        ramp_up_seconds=ramp_up,
        timeout_seconds=timeout,
        stop_on_error=stop_on_error
    )
    
    # Create engine
    engine = LoadEngine(test_config)
    
    click.echo(f"\n⚡ LoadForge - Starting load test...")
    click.echo(f"   URL: {url}")
    click.echo(f"   Method: {method.upper()}")
    click.echo(f"   Requests: {requests}")
    click.echo(f"   Concurrency: {concurrency}")
    click.echo()
    
    start_time = time.time()
    
    if no_live:
        # Run without live dashboard
        results = engine.run()
    else:
        # Run with live dashboard
        try:
            from .ui.dashboard import run_dashboard
            results = run_dashboard(engine, show_live=True)
        except ImportError:
            click.echo("Note: Rich not available, running without live dashboard")
            results = engine.run()
    
    elapsed = time.time() - start_time
    
    # Calculate statistics
    stats = Statistics()
    stats_result = stats.calculate(results, elapsed)
    
    # Print summary
    click.echo("\n" + "=" * 60)
    click.echo("📊 Test Results Summary")
    click.echo("=" * 60)
    click.echo(f"  Total Requests:    {stats_result.total_requests:,}")
    click.echo(f"  Successful:        {stats_result.successful_requests:,} ({stats_result.success_rate:.1f}%)")
    click.echo(f"  Failed:            {stats_result.failed_requests:,}")
    click.echo(f"  Duration:          {elapsed:.2f}s")
    click.echo(f"  Requests/sec:      {stats_result.requests_per_second:.2f}")
    click.echo()
    click.echo("⏱️  Response Times:")
    click.echo(f"  Min:               {stats_result.min_response_time_ms:.2f}ms")
    click.echo(f"  Max:               {stats_result.max_response_time_ms:.2f}ms")
    click.echo(f"  Average:           {stats_result.avg_response_time_ms:.2f}ms")
    click.echo(f"  P90:               {stats_result.p90_response_time_ms:.2f}ms")
    click.echo(f"  P95:               {stats_result.p95_response_time_ms:.2f}ms")
    click.echo(f"  P99:               {stats_result.p99_response_time_ms:.2f}ms")
    click.echo("=" * 60)
    
    # Generate report
    reporter = Reporter(stats_result, {
        "url": url,
        "method": method.upper(),
        "total_requests": requests,
        "concurrency": concurrency
    })
    
    if output:
        reporter.save(output, output_format)
        click.echo(f"\n📄 Report saved to: {output}")
    else:
        # Save to default location
        output_dir = Path(app_config.output.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        default_output = output_dir / f"loadforge_report_{timestamp}.{output_format}"
        reporter.save(str(default_output), output_format)
        click.echo(f"\n📄 Report saved to: {default_output}")


@cli.command()
@click.argument('results_file', type=click.Path(exists=True))
@click.option('--format', '-f', 'output_format', default='markdown',
              type=click.Choice(['json', 'markdown', 'csv', 'html']),
              help='Output format')
@click.option('--output', '-o', help='Output file path')
def report(results_file: str, output_format: str, output: Optional[str]):
    """
    📄 Generate report from saved results
    
    Example:
        loadforge report results.json -f html -o report.html
    """
    try:
        with open(results_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Reconstruct statistics from JSON
        from .core.stats import StatisticsResult, ResponseTimeDistribution, StatusCodeDistribution
        
        rt_dist = ResponseTimeDistribution(**data.get('distributions', {}).get('response_time', {}))
        sc_dist = StatusCodeDistribution(**data.get('distributions', {}).get('status_codes', {}))
        
        stats = StatisticsResult(
            total_requests=data['summary']['total_requests'],
            successful_requests=data['summary']['successful_requests'],
            failed_requests=data['summary']['failed_requests'],
            success_rate=data['summary']['success_rate'],
            total_duration_seconds=data['summary']['total_duration_seconds'],
            requests_per_second=data['summary']['requests_per_second'],
            min_response_time_ms=data['response_times']['min_ms'],
            max_response_time_ms=data['response_times']['max_ms'],
            avg_response_time_ms=data['response_times']['avg_ms'],
            median_response_time_ms=data['response_times']['median_ms'],
            p90_response_time_ms=data['response_times']['p90_ms'],
            p95_response_time_ms=data['response_times']['p95_ms'],
            p99_response_time_ms=data['response_times']['p99_ms'],
            std_dev_response_time_ms=data['response_times']['std_dev_ms'],
            total_bytes_received=data['data_transfer']['total_bytes'],
            bytes_per_second=data['data_transfer']['bytes_per_second'],
            avg_response_size_bytes=data['data_transfer']['avg_response_size_bytes'],
            response_time_distribution=rt_dist,
            status_code_distribution=sc_dist,
            error_types=data.get('errors', {})
        )
        
        reporter = Reporter(stats, data.get('config', {}))
        
        if output:
            reporter.save(output, output_format)
            click.echo(f"Report saved to: {output}")
        else:
            click.echo(reporter.to_markdown() if output_format == 'markdown' else reporter.to_json())
            
    except Exception as e:
        click.echo(f"Error processing results file: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--init', is_flag=True, help='Create default config file')
@click.option('--show', is_flag=True, help='Show current configuration')
@click.option('--file', 'config_file', default='loadforge.yaml', help='Config file path')
def config(init: bool, show: bool, config_file: str):
    """
    ⚙️  Manage LoadForge configuration
    
    Example:
        loadforge config --init
        loadforge config --show
    """
    if init:
        path = Path(config_file)
        if path.exists():
            click.echo(f"Config file already exists: {config_file}")
            if not click.confirm("Overwrite?"):
                return
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(DEFAULT_CONFIG_YAML)
        
        click.echo(f"Created config file: {config_file}")
        return
    
    if show:
        loaded = load_config(config_file)
        click.echo(f"Configuration from: {config_file}")
        click.echo(json.dumps(loaded.to_dict(), indent=2))
        return
    
    click.echo("Use --init to create a config file or --show to display current configuration")


@cli.command()
def methods():
    """📖 Show available HTTP methods"""
    click.echo("\nAvailable HTTP Methods:")
    for method in HttpMethod:
        click.echo(f"  • {method.value}")
    click.echo()


def main():
    """Main entry point"""
    cli()


if __name__ == '__main__':
    main()
