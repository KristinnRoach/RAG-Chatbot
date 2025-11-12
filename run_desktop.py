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
import atexit

# Global variable to track the Chainlit process
chainlit_process = None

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

def cleanup_chainlit():
    """Clean up the Chainlit process and its children"""
    global chainlit_process
    
    print("Cleanup initiated...")
    
    # First, try to clean up the tracked process
    if chainlit_process and chainlit_process.poll() is None:
        print(f"Terminating Chainlit server (PID: {chainlit_process.pid})...")
        try:
            # Try to kill the entire process group
            os.killpg(os.getpgid(chainlit_process.pid), signal.SIGTERM)
            chainlit_process.wait(timeout=3)
            print("✓ Chainlit server terminated gracefully")
        except (ProcessLookupError, PermissionError):
            # Process already dead or can't access process group
            print("✓ Process already terminated")
            pass
        except subprocess.TimeoutExpired:
            print("Force killing Chainlit server...")
            try:
                os.killpg(os.getpgid(chainlit_process.pid), signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                chainlit_process.kill()
            chainlit_process.wait()
            print("✓ Chainlit server force killed")
        except Exception as e:
            print(f"Error during cleanup: {e}")
            # Fallback to simple kill
            try:
                chainlit_process.kill()
                chainlit_process.wait()
            except:
                pass
    
    # Additional safeguard: Kill any remaining processes on port 8000
    # This handles cases where the process wasn't tracked properly
    try:
        result = subprocess.run(
            ["lsof", "-ti", ":8000"],
            capture_output=True,
            text=True,
            timeout=2
        )
        if result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            print(f"Cleaning up remaining processes on port 8000: {pids}")
            for pid in pids:
                try:
                    os.kill(int(pid), signal.SIGTERM)
                    print(f"✓ Killed process {pid}")
                except (ProcessLookupError, ValueError):
                    pass
            time.sleep(0.5)
    except Exception as e:
        print(f"Note: Could not check for remaining processes: {e}")
    
    print("✓ Cleanup complete")

def signal_handler(signum, frame):
    """Handle termination signals"""
    print(f"\nReceived signal {signum}. Cleaning up...")
    cleanup_chainlit()
    sys.exit(0)

def start_chainlit():
    """Start Chainlit server in background thread"""
    # Change to script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Start Chainlit as a subprocess we can control
    # Use process group so we can kill all child processes
    global chainlit_process
    chainlit_process = subprocess.Popen(
        [sys.executable, "-m", "chainlit", "run", "app.py", "--headless"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        preexec_fn=os.setsid  # Create new process group
    )

def on_closing():
    """Handler called when window is closing (including Cmd+Q)"""
    print("Window closing event triggered...")
    cleanup_chainlit()

def main():
    print("Starting RAG Chatbot...")
    
    # Register cleanup handlers
    atexit.register(cleanup_chainlit)
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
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
        min_size=(800, 600),
        # Enable file dialogs and other web features
        easy_drag=False  # Disable drag to prevent conflicts with file uploads
    )
    
    # Register the closing event handler - this catches Cmd+Q!
    window.events.closing += on_closing
    
    try:
        # Start the GUI with debug mode to see errors
        webview.start(debug=True)
    finally:
        # Clean up: terminate the Chainlit process when window closes
        print("Window closed. Cleaning up...")
        cleanup_chainlit()
        print("Exiting...")

if __name__ == "__main__":
    main()
