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

def start_chainlit():
    """Start Chainlit server in background thread"""
    # Change to script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Start Chainlit (suppress output)
    subprocess.run(
        [sys.executable, "-m", "chainlit", "run", "app.py", "--headless"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

def main():
    # Start Chainlit in background thread
    server_thread = threading.Thread(target=start_chainlit, daemon=True)
    server_thread.start()
    
    # Wait for server to start
    print("Starting RAG Chatbot...")
    time.sleep(3)
    
    # Create native window
    window = webview.create_window(
        title="RAG Chatbot",
        url="http://localhost:8000",
        width=1200,
        height=800,
        resizable=True,
        fullscreen=False,
        min_size=(800, 600)
    )
    
    # Start the GUI (blocks until window closes)
    webview.start()
    
    print("Window closed. Exiting...")

if __name__ == "__main__":
    main()
