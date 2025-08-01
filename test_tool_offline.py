#!/usr/bin/env python3
"""
Offline test script for OpenSearch Export Tool
Test all components without requiring OpenSearch server
"""

import sys
import os
import json
from datetime import datetime

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def test_imports():
    """Test that all modules can be imported successfully"""
    print("🧪 Testing module imports...")
    
    try:
        from opensearch_tool.config import ConfigManager
        print("  ✅ Config manager")
        
        from opensearch_tool.opensearch_connector import OpenSearchConnector
        print("  ✅ OpenSearch connector")
        
        from opensearch_tool.data_processor import DataProcessor
        print("  ✅ Data processor")
        
        from opensearch_tool.gui import OpenSearchToolGUI
        print("  ✅ GUI interface")
        
        from opensearch_tool.main import main
        print("  ✅ Main application")
        
        return True
    except Exception as e:
        print(f"  ❌ Import failed: {e}")
        return False

def test_config():
    """Test configuration management"""
    print("\n⚙️  Testing configuration...")
    
    try:
        from opensearch_tool.config import ConfigManager
        
        # Test loading config
        config_manager = ConfigManager()
        print(f"  ✅ Config loaded from: {config_manager.config_path}")
        
        # Test config validation
        valid, errors = config_manager.validate_config()
        if valid:
            print("  ✅ Configuration is valid")
        else:
            print(f"  ⚠️  Configuration warnings: {len(errors)} issues")
            for error in errors[:3]:  # Show first 3 errors
                print(f"     - {error}")
        
        # Test config updates
        config_manager.update_export_config(batch_size=5000)
        print("  ✅ Config update works")
        
        return True
    except Exception as e:
        print(f"  ❌ Config test failed: {e}")
        return False

def test_data_structures():
    """Test data structures and processing"""
    print("\n📊 Testing data structures...")
    
    try:
        import pandas as pd
        import pyarrow as pa
        
        # Create sample payment data
        sample_data = [
            {
                "_id": "tx_001",
                "_index": "payments-2024-01",
                "transaction_id": "TXN001",
                "amount": 150.00,
                "currency": "USD",
                "merchant_id": "MERCHANT_001",
                "timestamp": "2024-01-15T10:30:00Z",
                "status": "completed"
            },
            {
                "_id": "tx_002", 
                "_index": "payments-2024-01",
                "transaction_id": "TXN002",
                "amount": 75.50,
                "currency": "EUR",
                "merchant_id": "MERCHANT_002",
                "timestamp": "2024-01-15T11:15:00Z",
                "status": "pending"
            }
        ]
        
        # Test DataFrame creation
        df = pd.DataFrame(sample_data)
        print(f"  ✅ DataFrame created: {len(df)} rows, {len(df.columns)} columns")
        
        # Test Parquet conversion
        table = pa.Table.from_pandas(df)
        print("  ✅ Parquet conversion works")
        
        # Test JSON serialization
        json_str = json.dumps(sample_data, indent=2, default=str)
        print("  ✅ JSON serialization works")
        
        return True
    except Exception as e:
        print(f"  ❌ Data structure test failed: {e}")
        return False

def test_file_operations():
    """Test file I/O operations"""
    print("\n📁 Testing file operations...")
    
    try:
        import tempfile
        import json
        import pandas as pd
        
        # Create temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            print(f"  ✅ Temp directory created: {temp_dir}")
            
            # Test sample data
            sample_data = [
                {"id": 1, "name": "Test Transaction", "amount": 100.0},
                {"id": 2, "name": "Another Transaction", "amount": 200.0}
            ]
            
            df = pd.DataFrame(sample_data)
            
            # Test Parquet export
            parquet_file = os.path.join(temp_dir, "test.parquet")
            df.to_parquet(parquet_file)
            print("  ✅ Parquet export works")
            
            # Test JSON export
            json_file = os.path.join(temp_dir, "test.json")
            with open(json_file, 'w') as f:
                json.dump(sample_data, f)
            print("  ✅ JSON export works")
            
            # Test CSV export
            csv_file = os.path.join(temp_dir, "test.csv")
            df.to_csv(csv_file, index=False)
            print("  ✅ CSV export works")
            
            # Verify file sizes
            for file_path in [parquet_file, json_file, csv_file]:
                size = os.path.getsize(file_path)
                print(f"    {os.path.basename(file_path)}: {size} bytes")
        
        return True
    except Exception as e:
        print(f"  ❌ File operations test failed: {e}")
        return False

def test_gui_components():
    """Test GUI components (without actually showing GUI)"""
    print("\n🖼️  Testing GUI components...")
    
    try:
        import tkinter as tk
        
        # Test tkinter availability
        root = tk.Tk()
        root.withdraw()  # Hide the window
        print("  ✅ Tkinter is available")
        
        # Test creating GUI components (without showing)
        frame = tk.Frame(root)
        entry = tk.Entry(frame)
        button = tk.Button(frame, text="Test")
        print("  ✅ GUI widgets can be created")
        
        root.destroy()
        return True
    except Exception as e:
        print(f"  ❌ GUI test failed: {e}")
        return False

def main():
    """Run all offline tests"""
    print("🔧 OpenSearch Export Tool - Offline Testing")
    print("=" * 45)
    print("Testing tool components without OpenSearch server...")
    print()
    
    tests = [
        ("Module Imports", test_imports),
        ("Configuration", test_config),
        ("Data Structures", test_data_structures),
        ("File Operations", test_file_operations),
        ("GUI Components", test_gui_components),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"  ❌ {test_name} crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 45)
    print("📋 Test Summary:")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}: {test_name}")
        if result:
            passed += 1
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Tool is ready to use.")
        print("\nNext steps:")
        print("1. Configure your OpenSearch connection in config.yaml")
        print("2. Run: python run_tool.py (for GUI)")
        print("3. Or run: python -m opensearch_tool.main --cli (for CLI)")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check dependencies.")
        return 1

if __name__ == "__main__":
    sys.exit(main())