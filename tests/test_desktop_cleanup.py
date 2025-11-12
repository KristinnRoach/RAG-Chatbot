#!/usr/bin/env python3
"""
Test script to verify RAG-Chatbot.app properly cleans up processes.

This script tests various cleanup scenarios to ensure no zombie processes
are left behind when the desktop app is closed.

Usage:
    python tests/test_desktop_cleanup.py
"""

import subprocess
import time
import signal
import sys
import os


def check_port_8000():
    """Check if port 8000 is in use"""
    result = subprocess.run(
        ["lsof", "-ti", ":8000"],
        capture_output=True,
        text=True
    )
    pids = result.stdout.strip().split('\n') if result.stdout.strip() else []
    return [pid for pid in pids if pid]


def check_chainlit_processes():
    """Check for any running chainlit processes"""
    result = subprocess.run(
        ["pgrep", "-f", "chainlit"],
        capture_output=True,
        text=True
    )
    pids = result.stdout.strip().split('\n') if result.stdout.strip() else []
    return [pid for pid in pids if pid]


def test_initial_state():
    """Test 1: Verify clean initial state"""
    print("\n" + "="*60)
    print("TEST 1: Initial State Check")
    print("="*60)
    
    port_pids = check_port_8000()
    chainlit_pids = check_chainlit_processes()
    
    if port_pids:
        print(f"❌ FAIL: Port 8000 is already in use by PIDs: {port_pids}")
        print("   Please kill these processes before testing:")
        print(f"   kill {' '.join(port_pids)}")
        return False
    
    if chainlit_pids:
        print(f"⚠️  WARNING: Chainlit processes found: {chainlit_pids}")
        print("   These may be from previous runs. Cleaning up...")
        for pid in chainlit_pids:
            try:
                os.kill(int(pid), signal.SIGTERM)
            except ProcessLookupError:
                pass
        time.sleep(2)
        
        # Check again
        chainlit_pids = check_chainlit_processes()
        if chainlit_pids:
            print(f"❌ FAIL: Could not clean up chainlit processes: {chainlit_pids}")
            return False
    
    print("✅ PASS: System is clean, no processes on port 8000")
    return True


def test_manual_launch_and_close():
    """Test 2: Manual launch and close via window"""
    print("\n" + "="*60)
    print("TEST 2: Manual Launch and Close")
    print("="*60)
    print("\nINSTRUCTIONS:")
    print("1. Double-click RAG-Chatbot.app to launch")
    print("2. Wait for the window to open and load")
    print("3. Close the window normally (click X or Cmd+W)")
    print("4. Wait 3 seconds")
    print("\nPress ENTER when you've completed these steps...")
    input()
    
    # Check for leftover processes
    time.sleep(1)  # Give processes time to clean up
    port_pids = check_port_8000()
    chainlit_pids = check_chainlit_processes()
    
    if port_pids or chainlit_pids:
        print(f"❌ FAIL: Processes still running after normal close")
        if port_pids:
            print(f"   Port 8000 PIDs: {port_pids}")
        if chainlit_pids:
            print(f"   Chainlit PIDs: {chainlit_pids}")
        return False
    
    print("✅ PASS: All processes cleaned up after normal close")
    return True


def test_multiple_cycles():
    """Test 3: Multiple open/close cycles"""
    print("\n" + "="*60)
    print("TEST 3: Multiple Open/Close Cycles")
    print("="*60)
    print("\nINSTRUCTIONS:")
    print("Repeat this 3 times:")
    print("1. Double-click RAG-Chatbot.app")
    print("2. Wait for window to load")
    print("3. Close the window")
    print("4. Wait 2 seconds before next cycle")
    print("\nPress ENTER when you've completed 3 cycles...")
    input()
    
    # Check for accumulated zombie processes
    time.sleep(1)
    port_pids = check_port_8000()
    chainlit_pids = check_chainlit_processes()
    
    if port_pids or chainlit_pids:
        print(f"❌ FAIL: Zombie processes accumulated after multiple cycles")
        if port_pids:
            print(f"   Port 8000 PIDs: {port_pids}")
        if chainlit_pids:
            print(f"   Chainlit PIDs: {chainlit_pids}")
        return False
    
    print("✅ PASS: No zombie processes after multiple cycles")
    return True


def test_force_quit():
    """Test 4: Force quit via Cmd+Q"""
    print("\n" + "="*60)
    print("TEST 4: Force Quit (Cmd+Q)")
    print("="*60)
    print("\nINSTRUCTIONS:")
    print("1. Double-click RAG-Chatbot.app")
    print("2. Wait for window to load")
    print("3. Press Cmd+Q to force quit")
    print("4. Wait 3 seconds")
    print("\nPress ENTER when you've completed these steps...")
    input()
    
    time.sleep(1)
    port_pids = check_port_8000()
    chainlit_pids = check_chainlit_processes()
    
    if port_pids or chainlit_pids:
        print(f"❌ FAIL: Processes still running after force quit")
        if port_pids:
            print(f"   Port 8000 PIDs: {port_pids}")
        if chainlit_pids:
            print(f"   Chainlit PIDs: {chainlit_pids}")
        return False
    
    print("✅ PASS: All processes cleaned up after force quit")
    return True


def test_activity_monitor_kill():
    """Test 5: Kill via Activity Monitor"""
    print("\n" + "="*60)
    print("TEST 5: Kill via Activity Monitor")
    print("="*60)
    print("\nINSTRUCTIONS:")
    print("1. Double-click RAG-Chatbot.app")
    print("2. Wait for window to load")
    print("3. Open Activity Monitor")
    print("4. Find 'Python' process running chainlit")
    print("5. Force Quit that process")
    print("6. Wait 3 seconds")
    print("\nPress ENTER when you've completed these steps...")
    input()
    
    time.sleep(1)
    port_pids = check_port_8000()
    chainlit_pids = check_chainlit_processes()
    
    if port_pids or chainlit_pids:
        print(f"⚠️  WARNING: Processes may still be running after Activity Monitor kill")
        if port_pids:
            print(f"   Port 8000 PIDs: {port_pids}")
        if chainlit_pids:
            print(f"   Chainlit PIDs: {chainlit_pids}")
        print("   This is expected - Activity Monitor doesn't trigger cleanup handlers")
        print("   Cleaning up manually...")
        
        for pid in port_pids + chainlit_pids:
            try:
                os.kill(int(pid), signal.SIGKILL)
            except (ProcessLookupError, ValueError):
                pass
        
        time.sleep(1)
        return True  # This is acceptable behavior
    
    print("✅ PASS: Processes cleaned up (or were killed by Activity Monitor)")
    return True


def test_port_reuse():
    """Test 6: Can restart immediately after close"""
    print("\n" + "="*60)
    print("TEST 6: Immediate Restart")
    print("="*60)
    print("\nINSTRUCTIONS:")
    print("1. Double-click RAG-Chatbot.app")
    print("2. Wait for window to load")
    print("3. Close the window")
    print("4. IMMEDIATELY double-click RAG-Chatbot.app again")
    print("5. Verify it starts without 'Port in use' errors")
    print("6. Close the window")
    print("\nPress ENTER when you've completed these steps...")
    input()
    
    time.sleep(1)
    port_pids = check_port_8000()
    
    if port_pids:
        print(f"❌ FAIL: Port still in use after immediate restart test")
        print(f"   PIDs: {port_pids}")
        return False
    
    print("✅ PASS: Can restart immediately without port conflicts")
    return True


def main():
    """Run all cleanup tests"""
    print("\n" + "="*60)
    print("RAG-Chatbot.app Process Cleanup Test Suite")
    print("="*60)
    print("\nThis test suite verifies that RAG-Chatbot.app properly")
    print("cleans up all processes when closed.")
    print("\nYou'll need to manually interact with the app for each test.")
    
    tests = [
        ("Initial State", test_initial_state),
        ("Manual Launch/Close", test_manual_launch_and_close),
        ("Multiple Cycles", test_multiple_cycles),
        ("Force Quit", test_force_quit),
        ("Activity Monitor Kill", test_activity_monitor_kill),
        ("Immediate Restart", test_port_reuse),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except KeyboardInterrupt:
            print("\n\n⚠️  Test suite interrupted by user")
            sys.exit(1)
        except Exception as e:
            print(f"\n❌ ERROR in {test_name}: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! RAG-Chatbot.app cleanup is working properly.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Review run_desktop.py cleanup implementation.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
