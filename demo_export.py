#!/usr/bin/env python3
"""
Demo export script for OpenSearch Export Tool
"""

import sys
import os
import asyncio
from datetime import datetime, timedelta

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from opensearch_tool.config import ConfigManager
from opensearch_tool.data_processor import DataProcessor


def main():
    """Demo export with sample configuration"""
    print("OpenSearch Export Tool - Demo")
    print("=" * 35)
    
    # Load configuration
    config_manager = ConfigManager()
    
    # Configure for demo (small batch for testing)
    config_manager.update_export_config(
        output_format="json",  # JSON for easy viewing
        batch_size=1000,       # Small batch for demo
        max_workers=2,         # Limited workers
        output_directory="./demo_exports",
        compress=False,        # No compression for demo
        partition_by_date=False
    )
    
    # Set date range for last 7 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    
    config_manager.update_filter_config(
        indices="*",  # All indices
        start_date=start_date.strftime("%Y-%m-%d"),
        end_date=end_date.strftime("%Y-%m-%d")
    )
    
    print("Demo Configuration:")
    print(f"  Output Format: {config_manager.config.export.output_format}")
    print(f"  Batch Size: {config_manager.config.export.batch_size}")
    print(f"  Output Directory: {config_manager.config.export.output_directory}")
    print(f"  Date Range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    print(f"  Indices: {config_manager.config.filter.indices}")
    print()
    
    # Validate configuration
    valid, errors = config_manager.validate_config()
    if not valid:
        print("❌ Configuration errors:")
        for error in errors:
            print(f"  - {error}")
        return 1
    
    # Initialize processor
    processor = DataProcessor(config_manager.config)
    
    # Create event loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        print("Starting demo export...")
        
        def progress_callback(processed, total, message):
            progress = (processed / total) * 100 if total > 0 else 0
            print(f"\r{message} ({processed:,}/{total:,} docs - {progress:.1f}%)", end="", flush=True)
        
        def status_callback(message):
            print(f"\n📋 {message}")
        
        # Run export
        result = loop.run_until_complete(
            processor.export_data(
                progress_callback=progress_callback,
                status_callback=status_callback
            )
        )
        
        # Display results
        print("\n" + "=" * 50)
        print("📊 Demo Export Results:")
        print(f"Status: {'✅ SUCCESS' if result['success'] else '❌ FAILED'}")
        print(f"Message: {result['message']}")
        
        stats = result.get('stats', {})
        if stats:
            print(f"Total Documents: {stats.get('total_documents', 0):,}")
            print(f"Processed Documents: {stats.get('processed_documents', 0):,}")
            print(f"Files Created: {stats.get('files_created', 0)}")
            print(f"Duration: {stats.get('duration', 0):.2f} seconds")
            
            if stats.get('duration', 0) > 0:
                rate = stats.get('processed_documents', 0) / stats.get('duration', 1)
                print(f"Processing Rate: {rate:,.0f} docs/second")
        
        files = result.get('files', [])
        if files:
            print("\n📁 Created Files:")
            for file_path in files:
                try:
                    size = os.path.getsize(file_path) / 1024  # KB
                    print(f"  - {file_path} ({size:.1f} KB)")
                except:
                    print(f"  - {file_path}")
        
        errors = stats.get('errors', [])
        if errors:
            print("\n⚠️  Errors:")
            for error in errors:
                print(f"  - {error}")
        
        if result['success'] and files:
            print(f"\n🎉 Demo completed! Check files in: {config_manager.config.export.output_directory}")
        
        return 0 if result['success'] else 1
        
    except KeyboardInterrupt:
        print("\n⏸️  Demo cancelled by user")
        return 1
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        return 1
    finally:
        loop.close()


if __name__ == "__main__":
    sys.exit(main())