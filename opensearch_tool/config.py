"""
Configuration Manager for OpenSearch Tool
"""

import json
import os
import yaml
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class OpenSearchConfig:
    """OpenSearch connection configuration"""
    host: str = "localhost"
    port: int = 9200
    username: str = ""
    password: str = ""
    use_ssl: bool = False
    verify_certs: bool = True
    ca_certs: str = ""
    timeout: int = 60


@dataclass
class ExportConfig:
    """Export configuration"""
    output_format: str = "parquet"  # parquet, json, csv
    output_directory: str = "./exports"
    batch_size: int = 10000
    max_workers: int = 4
    compress: bool = True
    partition_by_date: bool = True
    date_field: str = "timestamp"


@dataclass
class FilterConfig:
    """Data filtering configuration"""
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    custom_query: Optional[str] = None
    indices: str = "*"
    fields: Optional[str] = None  # comma-separated field names
    max_records: Optional[int] = None  # maximum number of records to export
    field_filters: Optional[str] = None  # field filters in format: field1:value1,field2:value2


@dataclass
class ScheduleConfig:
    """Scheduling configuration"""
    enabled: bool = False
    interval_hours: int = 24
    incremental: bool = True
    last_run: Optional[str] = None


@dataclass
class ToolConfig:
    """Main tool configuration"""
    opensearch: OpenSearchConfig
    export: ExportConfig
    filter: FilterConfig
    schedule: ScheduleConfig

    def __post_init__(self):
        if isinstance(self.opensearch, dict):
            self.opensearch = OpenSearchConfig(**self.opensearch)
        if isinstance(self.export, dict):
            self.export = ExportConfig(**self.export)
        if isinstance(self.filter, dict):
            self.filter = FilterConfig(**self.filter)
        if isinstance(self.schedule, dict):
            self.schedule = ScheduleConfig(**self.schedule)


class ConfigManager:
    """Manages configuration for the OpenSearch tool"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
    
    def _load_config(self) -> ToolConfig:
        """Load configuration from file or create default"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    if self.config_path.endswith('.yaml') or self.config_path.endswith('.yml'):
                        data = yaml.safe_load(f)
                    else:
                        data = json.load(f)
                return ToolConfig(**data)
            except Exception as e:
                print(f"Error loading config: {e}. Using default configuration.")
        
        return ToolConfig(
            opensearch=OpenSearchConfig(),
            export=ExportConfig(),
            filter=FilterConfig(),
            schedule=ScheduleConfig()
        )
    
    def save_config(self) -> None:
        """Save configuration to file"""
        try:
            os.makedirs(os.path.dirname(self.config_path) or '.', exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                if self.config_path.endswith('.yaml') or self.config_path.endswith('.yml'):
                    yaml.dump(asdict(self.config), f, default_flow_style=False, indent=2)
                else:
                    json.dump(asdict(self.config), f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def update_opensearch_config(self, **kwargs) -> None:
        """Update OpenSearch configuration"""
        for key, value in kwargs.items():
            if hasattr(self.config.opensearch, key):
                setattr(self.config.opensearch, key, value)
        self.save_config()
    
    def update_export_config(self, **kwargs) -> None:
        """Update export configuration"""
        for key, value in kwargs.items():
            if hasattr(self.config.export, key):
                setattr(self.config.export, key, value)
        self.save_config()
    
    def update_filter_config(self, **kwargs) -> None:
        """Update filter configuration"""
        for key, value in kwargs.items():
            if hasattr(self.config.filter, key):
                setattr(self.config.filter, key, value)
        self.save_config()
    
    def update_schedule_config(self, **kwargs) -> None:
        """Update schedule configuration"""
        for key, value in kwargs.items():
            if hasattr(self.config.schedule, key):
                setattr(self.config.schedule, key, value)
        self.save_config()
    
    def get_connection_string(self) -> str:
        """Get formatted connection string"""
        config = self.config.opensearch
        protocol = "https" if config.use_ssl else "http"
        auth = f"{config.username}:{config.password}@" if config.username else ""
        return f"{protocol}://{auth}{config.host}:{config.port}"
    
    def validate_config(self) -> tuple[bool, list[str]]:
        """Validate configuration and return errors if any"""
        errors = []
        
        # Validate OpenSearch config
        if not self.config.opensearch.host:
            errors.append("OpenSearch host is required")
        
        if self.config.opensearch.port <= 0 or self.config.opensearch.port > 65535:
            errors.append("Invalid port number")
        
        # Validate export config
        if self.config.export.batch_size <= 0:
            errors.append("Batch size must be positive")
        
        if self.config.export.max_workers <= 0:
            errors.append("Max workers must be positive")
        
        if not self.config.export.output_directory:
            errors.append("Output directory is required")
        
        # Validate format
        valid_formats = ["parquet", "json", "csv"]
        if self.config.export.output_format not in valid_formats:
            errors.append(f"Output format must be one of: {', '.join(valid_formats)}")
        
        return len(errors) == 0, errors