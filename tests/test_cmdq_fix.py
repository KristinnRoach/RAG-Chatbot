#!/usr/bin/env python3
"""
Quick test to verify Cmd+Q cleanup fix
"""

import subprocess
import time
import os
import signal

def check_port_8000():
    """Check if port 8000 is in use"""
    result = subprocess.run(
        ["lsof", "-ti", ":8000"],
        capture_output=True,
        text=True
    )
    pids = result.stdout.strip().split('\n') if result.stdout.strip() else []
    return [pid for pid in pids if pid]

print("\n" + "="*60)
print("Cmd+Q Cleanup Fix Test")
print("="*60)

# Check initial state
print("\n1. Checking initial state...")
pids = check_port_8000()
if pids:
    print(f"⚠️  Port 8000 in use by PIDs: {pids}")
    print("   Cleaning up...")
    for pid in pids:
        try:
            os.kill(int(pid), signal.SIGTERM)
        except:
            pass
    time.sleep(2)
else:
    print("✓ Port 8000 is free")

# Test Cmd+Q
print("\n2. Testing Cmd+Q cleanup...")
print("\nINSTRUCTIONS:")
print("1. Double-click RAG-Chatbot.app")
print("2. Wait for window to load")
print("3. Press Cmd+Q to quit")
print("4. Wait 3 seconds")
print("\nPress ENTER when done...")
input()

time.sleep(1)
pids = check_port_8000()

if pids:
    print(f"\n❌ FAIL: Processes still running: {pids}")
    print("   The fix didn't work. Cleaning up manually...")
    for pid in pids:
        try:
            os.kill(int(pid), signal.SIGKILL)
        except:
            pass
else:
    print("\n✅ SUCCESS: Cmd+Q properly cleaned up all processes!")
    print("   The fix is working!")

print("\n" + "="*60)
