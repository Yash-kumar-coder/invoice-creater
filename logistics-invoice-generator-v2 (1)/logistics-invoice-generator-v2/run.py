import subprocess
import sys
import os
import threading
import webbrowser
import time

def open_browser():
    time.sleep(1.5)
    webbrowser.open('http://localhost:5000')

def main():
    print("=" * 50)
    print("  Logistics Invoice Generator")
    print("=" * 50)
    print("\n✅ Starting server at: http://localhost:5000")
    print("   Browser will open automatically...")
    print("\n   Press Ctrl+C to stop.\n")

    threading.Thread(target=open_browser, daemon=True).start()

    backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend')
    subprocess.run([sys.executable, 'app.py'], cwd=backend_dir)

if __name__ == '__main__':
    main()
