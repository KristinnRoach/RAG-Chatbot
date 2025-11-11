#!/usr/bin/env python3
"""
Desktop launcher for RAG Chatbot using PyWebView
Opens the Chainlit app in a native window instead of browser
"""

import webview
import threading
import time
import subprocess
import sys
import os
import signal
import socket

def is_port_in_use(port):
    """Check if a port is already in use"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0

def kill_existing_chainlit():
    """Kill any existing Chainlit processes on port 8000"""
    try:
        # Find and kill process using port 8000
        result = subprocess.run(
            ["lsof", "-ti", ":8000"],
            capture_output=True,
            text=True
        )
        if result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            for pid in pids:
                try:
                    os.kill(int(pid), signal.SIGTERM)
                    print(f"Killed existing process on port 8000 (PID: {pid})")
                except ProcessLookupError:
                    pass
            time.sleep(1)
    except Exception as e:
        print(f"Note: Could not check for existing processes: {e}")

def start_chainlit():
    """Start Chainlit server in background thread"""
    # Change to script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Start Chainlit (show output for debugging)
    subprocess.run(
        [sys.executable, "-m", "chainlit", "run", "app.py", "--headless"]
    )

def main():
    print("Starting RAG Chatbot...")
    
    # Kill any existing Chainlit processes
    if is_port_in_use(8000):
        print("Port 8000 is in use. Cleaning up...")
        kill_existing_chainlit()
    
    # Start Chainlit in background thread
    server_thread = threading.Thread(target=start_chainlit, daemon=True)
    server_thread.start()
    
    # Wait for server to start
    print("Waiting for server to start...")
    for i in range(10):
        if is_port_in_use(8000):
            print("Server is ready!")
            break
        time.sleep(1)
    else:
        print("Warning: Server may not have started properly")
    
    # Create native window with file access enabled
    window = webview.create_window(
        title="RAG Chatbot",
        url="http://localhost:8000",
        width=1200,
        height=800,
        resizable=True,
        fullscreen=False,
        min_size=(800, 600)
    )
    
    # Start the GUI with debug mode to see errors
    webview.start(debug=True)
    
    print("Window closed. Exiting...")

if __name__ == "__main__":
    main()
