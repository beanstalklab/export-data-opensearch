#!/usr/bin/env python3
"""
Quick connection test script for OpenSearch Export Tool
"""

import sys
import os

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from opensearch_tool.config import ConfigManager
from opensearch_tool.opensearch_connector import OpenSearchConnector


def main():
    """Test OpenSearch connection"""
    print("OpenSearch Connection Test")
    print("=" * 30)
    
    # Load configuration
    config_manager = ConfigManager()
    print(f"Config file: {config_manager.config_path}")
    
    # Display current config
    config = config_manager.config.opensearch
    print(f"Host: {config.host}")
    print(f"Port: {config.port}")
    print(f"Username: {config.username}")
    print(f"SSL: {config.use_ssl}")
    print()
    
    # Test connection
    print("Testing connection...")
    connector = OpenSearchConnector(config_manager.config)
    
    success, message = connector.test_connection()
    
    if success:
        print(f"✅ SUCCESS: {message}")
        
        # Get indices if connection successful
        print("\nAvailable indices:")
        indices = connector.get_indices()
        if indices:
            for i, index in enumerate(indices[:10], 1):  # Show first 10
                print(f"  {i}. {index}")
            if len(indices) > 10:
                print(f"  ... and {len(indices) - 10} more")
        else:
            print("  No indices found or error retrieving indices")
            
    else:
        print(f"❌ FAILED: {message}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())