#!/usr/bin/env python3
"""
Test file copy functionality for persistent file management.
Tests the copy_to_persistent() function before integrating into app.py
"""

import os
import sys
import shutil
import tempfile

# Add parent directory to path to import from app.py later
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_copy_to_persistent(copy_func, test_dir):
    """Test the copy_to_persistent function"""
    
    print("\n" + "="*60)
    print("Testing copy_to_persistent() function")
    print("="*60)
    
    # Create test source file
    source_file = os.path.join(test_dir, "source_test.txt")
    with open(source_file, "w") as f:
        f.write("Test content for persistent file management")
    
    # Test 1: Basic copy
    print("\nTest 1: Basic file copy")
    dest_dir = os.path.join(test_dir, "persistent")
    os.makedirs(dest_dir, exist_ok=True)
    
    result = copy_func(source_file, "test.txt", dest_dir)
    
    if result and os.path.exists(os.path.join(dest_dir, "test.txt")):
        print("✅ PASS: File copied successfully")
    else:
        print("❌ FAIL: File not copied")
        return False
    
    # Test 2: Duplicate filename handling
    print("\nTest 2: Duplicate filename handling")
    result2 = copy_func(source_file, "test.txt", dest_dir)
    
    # Should create test_1.txt or similar
    files = os.listdir(dest_dir)
    if len(files) == 2:
        print(f"✅ PASS: Created unique filename: {files}")
    else:
        print(f"❌ FAIL: Expected 2 files, got {len(files)}: {files}")
        return False
    
    # Test 3: Invalid source path
    print("\nTest 3: Invalid source path handling")
    result3 = copy_func("/nonexistent/file.txt", "test.txt", dest_dir)
    
    if not result3:
        print("✅ PASS: Properly handled invalid source")
    else:
        print("❌ FAIL: Should have returned False for invalid source")
        return False
    
    # Test 4: Permission handling (create read-only dest dir)
    print("\nTest 4: Permission error handling")
    readonly_dir = os.path.join(test_dir, "readonly")
    os.makedirs(readonly_dir, exist_ok=True)
    os.chmod(readonly_dir, 0o444)  # Read-only
    
    result4 = copy_func(source_file, "test.txt", readonly_dir)
    
    # Restore permissions for cleanup
    os.chmod(readonly_dir, 0o755)
    
    if not result4:
        print("✅ PASS: Properly handled permission error")
    else:
        print("❌ FAIL: Should have returned False for permission error")
        return False
    
    # Test 5: Preserve file content
    print("\nTest 5: File content preservation")
    with open(os.path.join(dest_dir, "test.txt"), "r") as f:
        content = f.read()
    
    if content == "Test content for persistent file management":
        print("✅ PASS: File content preserved")
    else:
        print("❌ FAIL: File content corrupted")
        return False
    
    print("\n" + "="*60)
    print("✅ All tests passed!")
    print("="*60)
    return True


def copy_to_persistent_impl(source_path, filename, dest_dir):
    """
    Copy a file to the persistent directory with conflict handling.
    
    Args:
        source_path: Path to source file
        filename: Desired filename in destination
        dest_dir: Destination directory
        
    Returns:
        str: Path to copied file, or None if failed
    """
    try:
        # Validate source exists
        if not os.path.exists(source_path):
            print(f"Error: Source file does not exist: {source_path}")
            return None
        
        # Ensure destination directory exists
        os.makedirs(dest_dir, exist_ok=True)
        
        # Handle filename conflicts
        dest_path = os.path.join(dest_dir, filename)
        base_name, ext = os.path.splitext(filename)
        counter = 1
        
        while os.path.exists(dest_path):
            new_filename = f"{base_name}_{counter}{ext}"
            dest_path = os.path.join(dest_dir, new_filename)
            counter += 1
        
        # Copy the file
        shutil.copy2(source_path, dest_path)
        
        print(f"✓ Copied: {filename} -> {os.path.basename(dest_path)}")
        return dest_path
        
    except PermissionError as e:
        print(f"Error: Permission denied: {e}")
        return None
    except Exception as e:
        print(f"Error copying file: {e}")
        return None


if __name__ == "__main__":
    # Create temporary test directory
    with tempfile.TemporaryDirectory() as test_dir:
        print("Testing copy_to_persistent implementation...")
        success = test_copy_to_persistent(copy_to_persistent_impl, test_dir)
        sys.exit(0 if success else 1)
