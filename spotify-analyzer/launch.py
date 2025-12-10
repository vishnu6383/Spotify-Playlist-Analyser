"""
Launch Script for Spotify Playlist Analyzer
============================================
This script provides an easy way to launch the web application.

Usage: python launch.py
"""

import os
import sys
import webbrowser
import time
from threading import Timer

def check_dependencies():
    """Check if required packages are installed."""
    missing = []
    
    try:
        import flask
    except ImportError:
        missing.append('flask')
    
    try:
        import flask_cors
    except ImportError:
        missing.append('flask-cors')
    
    try:
        import waitress
    except ImportError:
        missing.append('waitress')
    
    if missing:
        print("Missing dependencies detected!")
        print(f"   Please install: {', '.join(missing)}")
        print(f"\n   Run: pip install {' '.join(missing)}")
        return False
    
    return True

def open_browser():
    """Open browser after a short delay."""
    time.sleep(2)
    webbrowser.open('http://localhost:5000')

def main():
    """Main launch function."""
    print("=" * 70)
    print(" " * 15 + "SPOTIFY PLAYLIST ANALYZER")
    print("=" * 70)
    print()
    
    # Check dependencies
    print("Checking dependencies...")
    if not check_dependencies():
        print("Attempting automated setup via PowerShell script 'scripts/setup_and_launch.ps1'...")
        try:
            # On Windows, try to run the PowerShell helper
            import subprocess
            subprocess.call(['powershell', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(os.path.dirname(__file__), 'scripts', 'setup_and_launch.ps1')])
            return
        except Exception as e:
            print(f"Automated setup failed: {e}")
            sys.exit(1)

    print("All dependencies found!")
    print()
    
    # Change to backend directory
    backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
    
    if not os.path.exists(backend_dir):
        print("Backend directory not found!")
        print(f"   Looking for: {backend_dir}")
        sys.exit(1)
    
    os.chdir(backend_dir)
    
    print("Starting Flask web server...")
    print()
    print("=" * 70)
    print("Application will open in your browser at:")
    print("   http://localhost:5000")
    print()
    print("Features available:")
    print("   - Upload your playlist (CSV/Excel)")
    print("   - View demo analysis")
    print("   - Interactive charts and insights")
    print("   - Export analysis data")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 70)
    print()
    
    # Open browser in background
    Timer(2.0, open_browser).start()
    
    # Import and run Flask app with waitress
    try:
        from app import app
        from waitress import serve
        print("Starting server with Waitress...")
        serve(app, host='0.0.0.0', port=5000, threads=4)
    except KeyboardInterrupt:
        print("\n\n" + "=" * 70)
        print("Server stopped. Thank you for using Spotify Playlist Analyzer!")
        print("=" * 70)
    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
