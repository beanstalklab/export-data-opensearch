#!/usr/bin/env python3
"""
Fix script for AsyncOpenSearch support
This script detects and fixes missing async support in opensearch-py
"""

import sys
import subprocess
import os

def check_async_support():
    """Check if AsyncOpenSearch is available"""
    try:
        from opensearchpy import AsyncOpenSearch
        print("✅ AsyncOpenSearch is available")
        return True
    except ImportError:
        print("❌ AsyncOpenSearch is not available")
        return False

def fix_async_support():
    """Install opensearch-py with async support"""
    print("🔧 Installing opensearch-py with async support...")
    
    try:
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "opensearch-py[async]"
        ], check=True, capture_output=True, text=True)
        
        print("✅ Successfully installed async support")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install async support: {e}")
        if e.stdout:
            print(f"Output: {e.stdout}")
        if e.stderr:
            print(f"Error: {e.stderr}")
        return False

def main():
    """Main function"""
    print("🔍 OpenSearch Async Support Fix")
    print("=" * 35)
    
    # Check current status
    if check_async_support():
        print("\n🎉 AsyncOpenSearch is already available!")
        print("Your OpenSearch Export Tool should work correctly.")
        return 0
    
    print("\n⚠️  AsyncOpenSearch is missing. This is required for the tool.")
    print("This usually happens when opensearch-py was installed without async extras.")
    
    # Ask user for permission
    response = input("\n❓ Would you like to fix this automatically? (y/n): ").lower().strip()
    
    if response in ('y', 'yes'):
        if fix_async_support():
            print("\n🔄 Checking async support again...")
            if check_async_support():
                print("\n🎉 Success! AsyncOpenSearch is now available.")
                print("\nYou can now run the tool:")
                print("  python run_tool.py")
                return 0
            else:
                print("\n❌ Still having issues. Please try manual installation:")
                print("  pip install 'opensearch-py[async]'")
                return 1
        else:
            print("\n❌ Automatic fix failed. Please try manual installation:")
            print("  pip install 'opensearch-py[async]'")
            return 1
    else:
        print("\n💡 To fix manually, run:")
        print("  pip install 'opensearch-py[async]'")
        return 1

if __name__ == "__main__":
    sys.exit(main())