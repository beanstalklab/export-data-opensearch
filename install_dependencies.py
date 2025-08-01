#!/usr/bin/env python3
"""
Install dependencies for OpenSearch Export Tool
"""

import sys
import subprocess
import os


def install_pip_requirements():
    """Install requirements using pip"""
    requirements_file = "requirements.txt"
    
    if not os.path.exists(requirements_file):
        print(f"❌ {requirements_file} not found!")
        return False
    
    try:
        print("📦 Installing dependencies...")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", requirements_file
        ], check=True, capture_output=True, text=True)
        
        print("✅ Dependencies installed successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies:")
        print(f"Error: {e}")
        if e.stdout:
            print(f"Output: {e.stdout}")
        if e.stderr:
            print(f"Error output: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    required = (3, 8)
    
    if version >= required:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Requires Python {required[0]}.{required[1]}+")
        return False


def check_tkinter():
    """Check if tkinter is available"""
    try:
        import tkinter
        print("✅ Tkinter - Available")
        return True
    except ImportError:
        print("❌ Tkinter - Not available")
        print("   On Ubuntu/Debian: sudo apt-get install python3-tk")
        print("   On CentOS/RHEL: sudo yum install tkinter")
        print("   On Windows/macOS: Usually included with Python")
        return False


def main():
    """Main installation function"""
    print("OpenSearch Export Tool - Dependency Installation")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return 1
    
    # Check tkinter
    if not check_tkinter():
        print("\n⚠️  Warning: Tkinter not available. GUI mode will not work.")
        print("CLI mode will still be available.")
    
    # Install pip requirements
    print("\n📋 Installing Python packages...")
    if not install_pip_requirements():
        return 1
    
    print("\n🎉 Installation completed!")
    print("\nNext steps:")
    print("1. Copy config_sample.yaml to config.yaml")
    print("2. Edit config.yaml with your OpenSearch settings")
    print("3. Run the tool:")
    print("   - GUI mode: python run_tool.py")
    print("   - CLI mode: python -m opensearch_tool.main --cli")
    print("   - Test connection: python test_connection.py")
    print("   - Demo export: python demo_export.py")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())