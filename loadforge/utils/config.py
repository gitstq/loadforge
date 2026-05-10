"""
LoadForge - Configuration Management
Load and manage configuration from files and environment.
"""

import os
import json
import yaml
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any, List


@dataclass
class RequestDefaults:
    """Default request settings"""
    timeout: float = 30.0
    follow_redirects: bool = True
    headers: Dict[str, str] = field(default_factory=dict)


@dataclass
class LoadTestDefaults:
    """Default load test settings"""
    total_requests: int = 100
    concurrency: int = 10
    ramp_up_seconds: float = 0.0
    stop_on_error: bool = False


@dataclass
class OutputSettings:
    """Output and reporting settings"""
    format: str = "json"  # json, markdown, csv, html
    save_results: bool = True
    output_dir: str = "./loadforge_reports"
    verbose: bool = False


@dataclass
class Config:
    """Main configuration class"""
    request: RequestDefaults = field(default_factory=RequestDefaults)
    load_test: LoadTestDefaults = field(default_factory=LoadTestDefaults)
    output: OutputSettings = field(default_factory=OutputSettings)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Config":
        """Create config from dictionary"""
        request_data = data.get("request", {})
        load_test_data = data.get("load_test", {})
        output_data = data.get("output", {})
        
        return cls(
            request=RequestDefaults(**request_data),
            load_test=LoadTestDefaults(**load_test_data),
            output=OutputSettings(**output_data)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            "request": asdict(self.request),
            "load_test": asdict(self.load_test),
            "output": asdict(self.output)
        }


def load_config(filepath: Optional[str] = None) -> Config:
    """
    Load configuration from file
    
    Supports:
    - YAML files (.yaml, .yml)
    - JSON files (.json)
    - Environment variables (LOADFORGE_*)
    
    Args:
        filepath: Path to config file
        
    Returns:
        Config object
    """
    config_data = {}
    
    # Load from file if provided
    if filepath:
        path = Path(filepath)
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                if path.suffix in ['.yaml', '.yml']:
                    config_data = yaml.safe_load(f) or {}
                elif path.suffix == '.json':
                    config_data = json.load(f)
    
    # Override with environment variables
    env_overrides = _load_env_config()
    config_data = _deep_merge(config_data, env_overrides)
    
    return Config.from_dict(config_data)


def _load_env_config() -> Dict[str, Any]:
    """Load configuration from environment variables"""
    env_config = {}
    
    # Request settings
    if "LOADFORGE_TIMEOUT" in os.environ:
        env_config.setdefault("request", {})["timeout"] = float(os.environ["LOADFORGE_TIMEOUT"])
    
    if "LOADFORGE_FOLLOW_REDIRECTS" in os.environ:
        env_config.setdefault("request", {})["follow_redirects"] = os.environ["LOADFORGE_FOLLOW_REDIRECTS"].lower() == "true"
    
    # Load test settings
    if "LOADFORGE_TOTAL_REQUESTS" in os.environ:
        env_config.setdefault("load_test", {})["total_requests"] = int(os.environ["LOADFORGE_TOTAL_REQUESTS"])
    
    if "LOADFORGE_CONCURRENCY" in os.environ:
        env_config.setdefault("load_test", {})["concurrency"] = int(os.environ["LOADFORGE_CONCURRENCY"])
    
    if "LOADFORGE_RAMP_UP" in os.environ:
        env_config.setdefault("load_test", {})["ramp_up_seconds"] = float(os.environ["LOADFORGE_RAMP_UP"])
    
    if "LOADFORGE_STOP_ON_ERROR" in os.environ:
        env_config.setdefault("load_test", {})["stop_on_error"] = os.environ["LOADFORGE_STOP_ON_ERROR"].lower() == "true"
    
    # Output settings
    if "LOADFORGE_OUTPUT_FORMAT" in os.environ:
        env_config.setdefault("output", {})["format"] = os.environ["LOADFORGE_OUTPUT_FORMAT"]
    
    if "LOADFORGE_OUTPUT_DIR" in os.environ:
        env_config.setdefault("output", {})["output_dir"] = os.environ["LOADFORGE_OUTPUT_DIR"]
    
    if "LOADFORGE_VERBOSE" in os.environ:
        env_config.setdefault("output", {})["verbose"] = os.environ["LOADFORGE_VERBOSE"].lower() == "true"
    
    return env_config


def _deep_merge(base: Dict, override: Dict) -> Dict:
    """Deep merge two dictionaries"""
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def save_config(config: Config, filepath: str) -> bool:
    """
    Save configuration to file
    
    Args:
        config: Config object
        filepath: Output file path
        
    Returns:
        True if successful
    """
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            if path.suffix in ['.yaml', '.yml']:
                yaml.dump(config.to_dict(), f, default_flow_style=False)
            else:
                json.dump(config.to_dict(), f, indent=2)
        
        return True
    except Exception as e:
        print(f"Error saving config: {e}")
        return False


# Default config file templates
DEFAULT_CONFIG_YAML = """# LoadForge Configuration File

# Request settings
request:
  timeout: 30.0
  follow_redirects: true
  headers: {}

# Load test settings
load_test:
  total_requests: 100
  concurrency: 10
  ramp_up_seconds: 0.0
  stop_on_error: false

# Output settings
output:
  format: json
  save_results: true
  output_dir: ./loadforge_reports
  verbose: false
"""

DEFAULT_CONFIG_JSON = """{
  "request": {
    "timeout": 30.0,
    "follow_redirects": true,
    "headers": {}
  },
  "load_test": {
    "total_requests": 100,
    "concurrency": 10,
    "ramp_up_seconds": 0.0,
    "stop_on_error": false
  },
  "output": {
    "format": "json",
    "save_results": true,
    "output_dir": "./loadforge_reports",
    "verbose": false
  }
}
"""
