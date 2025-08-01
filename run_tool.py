#!/usr/bin/env python3
"""
Quick run script for OpenSearch Export Tool
"""

import sys
import os

def main():
    """Main entry point for running the tool"""
    
    # Add current directory to Python path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_dir)
    
    # Import and run main function
    try:
        from opensearch_tool.main import main as tool_main
        sys.exit(tool_main())
    except ImportError as e:
        error_msg = str(e)
        print(f"❌ Import error: {e}")
        
        # Check if it's AsyncOpenSearch issue
        if "AsyncOpenSearch" in error_msg:
            print("\n🔍 Detected AsyncOpenSearch missing issue!")
            print("This is a common issue. Let's fix it...")
            print("\n🔧 Quick fix:")
            print("  pip install 'opensearch-py[async]'")
            print("\n📋 Or run the fix script:")
            print("  python fix_async_support.py")
        else:
            print("\n🔧 Possible solutions:")
            print("1. Install dependencies: pip install -r requirements.txt")
            print("2. Or run: python install_dependencies.py")
            print("3. Or run directly: python -m opensearch_tool.main")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting tool: {e}")
        print("\n🔧 Try running directly: python -m opensearch_tool.main")
        sys.exit(1)

if __name__ == "__main__":
    main()