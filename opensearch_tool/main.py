"""
Main entry point for OpenSearch Export Tool
"""

import sys
import os
import argparse
import logging
from pathlib import Path

# Add the tool directory to Python path
tool_dir = Path(__file__).parent.parent
sys.path.insert(0, str(tool_dir))

from opensearch_tool.gui import OpenSearchToolGUI
from opensearch_tool.config import ConfigManager
from opensearch_tool.data_processor import DataProcessor


def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('opensearch_tool.log', encoding='utf-8')
        ]
    )


def run_cli_export(config_path: str = None, **kwargs):
    """Run export from command line"""
    try:
        # Load configuration
        config_manager = ConfigManager(config_path or "config.yaml")
        
        # Update config with CLI arguments
        if kwargs:
            for key, value in kwargs.items():
                if hasattr(config_manager.config.export, key) and value is not None:
                    setattr(config_manager.config.export, key, value)
                elif hasattr(config_manager.config.filter, key) and value is not None:
                    setattr(config_manager.config.filter, key, value)
                elif hasattr(config_manager.config.opensearch, key) and value is not None:
                    setattr(config_manager.config.opensearch, key, value)
                elif key == 'field_filters' and value is not None:
                    config_manager.config.filter.field_filters = value
                elif key == 'max_records' and value is not None:
                    config_manager.config.filter.max_records = value
                elif key == 'date_field' and value is not None:
                    config_manager.config.export.date_field = value
        
        # Validate configuration
        valid, errors = config_manager.validate_config()
        if not valid:
            print("Configuration errors:")
            for error in errors:
                print(f"  - {error}")
            return 1
        
        # Run export
        print("Starting OpenSearch export...")
        processor = DataProcessor(config_manager.config)
        
        import asyncio
        
        def progress_callback(processed, total, message):
            progress = (processed / total) * 100 if total > 0 else 0
            print(f"\r{message} ({processed:,}/{total:,} docs - {progress:.1f}%)", end="", flush=True)
        
        def status_callback(message):
            print(f"\n{message}")
        
        # Run async export
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(
                processor.export_data(
                    progress_callback=progress_callback,
                    status_callback=status_callback
                )
            )
            
            # Print results
            print("\n" + "="*50)
            print("Export Results:")
            print(f"Status: {'SUCCESS' if result['success'] else 'FAILED'}")
            print(f"Message: {result['message']}")
            
            stats = result.get('stats', {})
            if stats:
                print(f"Total Documents: {stats.get('total_documents', 0):,}")
                print(f"Processed Documents: {stats.get('processed_documents', 0):,}")
                print(f"Files Created: {stats.get('files_created', 0)}")
                print(f"Duration: {stats.get('duration', 0):.2f} seconds")
            
            files = result.get('files', [])
            if files:
                print("\nCreated Files:")
                for file_path in files:
                    print(f"  - {file_path}")
            
            errors = stats.get('errors', [])
            if errors:
                print("\nErrors:")
                for error in errors:
                    print(f"  - {error}")
            
            return 0 if result['success'] else 1
            
        finally:
            loop.close()
        
    except Exception as e:
        print(f"Export failed: {e}")
        logging.exception("Export failed")
        return 1


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="OpenSearch Export Tool - Export data from OpenSearch with GUI or CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run with GUI (default)
  python -m opensearch_tool.main
  
  # Run CLI export with default config
  python -m opensearch_tool.main --cli
  
  # Run CLI export with custom settings
  python -m opensearch_tool.main --cli --host localhost --port 9200 --indices "logs-*" --output-dir ./exports
  
  # Export first 10K records only
  python -m opensearch_tool.main --cli --max-records 10000
  
  # Filter payment data by transaction type and amount
  python -m opensearch_tool.main --cli --field-filters "enrich_txn.s_base_txn_type:purchase,enrich_txn.n_amount:>100000"
  
  # Use custom date field for filtering
  python -m opensearch_tool.main --cli --date-field "@timestamp" --start-date "2025-07-25" --end-date "2025-07-31"
  
  # Filter logs with specific date field
  python -m opensearch_tool.main --cli --indices "logs-*" --date-field "event_time" --start-date "2025-07-01"
  
  # Combine multiple filters with custom date field
  python -m opensearch_tool.main --cli --indices "payment-*" --date-field "d_create" --max-records 5000 --field-filters "status:completed" --output-format parquet
  
  # Run with custom config file
  python -m opensearch_tool.main --config my_config.yaml
        """
    )
    
    # General options
    parser.add_argument('--cli', action='store_true', 
                       help='Run in CLI mode (no GUI)')
    parser.add_argument('--config', type=str, default='config.yaml',
                       help='Configuration file path (default: config.yaml)')
    parser.add_argument('--log-level', type=str, default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Log level (default: INFO)')
    
    # OpenSearch connection options
    parser.add_argument('--host', type=str,
                       help='OpenSearch host')
    parser.add_argument('--port', type=int,
                       help='OpenSearch port')
    parser.add_argument('--username', type=str,
                       help='OpenSearch username')
    parser.add_argument('--password', type=str,
                       help='OpenSearch password')
    parser.add_argument('--use-ssl', action='store_true',
                       help='Use SSL connection')
    parser.add_argument('--verify-certs', action='store_true',
                       help='Verify SSL certificates')
    
    # Export options
    parser.add_argument('--output-dir', type=str,
                       help='Output directory for exported files')
    parser.add_argument('--output-format', type=str, 
                       choices=['parquet', 'json', 'csv'],
                       help='Output format')
    parser.add_argument('--batch-size', type=int,
                       help='Batch size for export')
    parser.add_argument('--max-workers', type=int,
                       help='Maximum number of worker threads')
    parser.add_argument('--compress', action='store_true',
                       help='Enable compression')
    parser.add_argument('--partition-by-date', action='store_true',
                       help='Partition output by date')
    
    # Filter options
    parser.add_argument('--indices', type=str,
                       help='Indices to export (comma-separated or *)')
    parser.add_argument('--start-date', type=str,
                       help='Start date for export (YYYY-MM-DD)')
    parser.add_argument('--end-date', type=str,
                       help='End date for export (YYYY-MM-DD)')
    parser.add_argument('--fields', type=str,
                       help='Fields to export (comma-separated)')
    parser.add_argument('--custom-query', type=str,
                       help='Custom query JSON')
    parser.add_argument('--max-records', type=int,
                       help='Maximum number of records to export')
    parser.add_argument('--field-filters', type=str,
                       help='Field filters in format: field1:value1,field2:value2')
    parser.add_argument('--date-field', type=str,
                       help='Date field name for filtering (e.g., timestamp, d_create, @timestamp)')
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    
    if args.cli:
        # Run CLI mode
        cli_args = {
            'host': args.host,
            'port': args.port,
            'username': args.username,
            'password': args.password,
            'use_ssl': args.use_ssl,
            'verify_certs': args.verify_certs,
            'output_directory': args.output_dir,
            'output_format': args.output_format,
            'batch_size': args.batch_size,
            'max_workers': args.max_workers,
            'compress': args.compress,
            'partition_by_date': args.partition_by_date,
            'indices': args.indices,
            'start_date': args.start_date,
            'end_date': args.end_date,
            'fields': args.fields,
            'custom_query': args.custom_query,
            'max_records': args.max_records,
            'field_filters': args.field_filters,
            'date_field': args.date_field
        }
        
        # Remove None values
        cli_args = {k: v for k, v in cli_args.items() if v is not None}
        
        return run_cli_export(args.config, **cli_args)
    else:
        # Run GUI mode
        try:
            print("Starting OpenSearch Export Tool GUI...")
            app = OpenSearchToolGUI()
            app.run()
            return 0
        except Exception as e:
            print(f"Failed to start GUI: {e}")
            logging.exception("GUI startup failed")
            return 1


if __name__ == "__main__":
    sys.exit(main())