"""
Test script for the face verification fix.
"""

import numpy as np
import os

def test_fix():
    print("=== Testing Face Verification Fix ===")
    
    # Check if the scan_face.html file has been updated correctly
    try:
        with open('templates/scan_face.html', 'r') as f:
            content = f.read()
            
        # Check for the specific fixes
        fixes = [
            ("capture only one frame", "let captured = false" in content),
            ("single frame capture", "setTimeout" in content and "setInterval" not in content),
            ("face_frames: [imageData]" in content, "face_frames: [imageData]" in content)
        ]
        
        print("Checking fixes in scan_face.html:")
        for fix_name, is_fixed in fixes:
            status = "✓ FIXED" if is_fixed else "✗ NOT FIXED"
            print(f"  {status}: {fix_name}")
            
        if all(is_fixed for _, is_fixed in fixes):
            print("\n✅ JavaScript fixes have been applied successfully!")
        else:
            print("\n❌ Some JavaScript fixes are missing.")
            
    except Exception as e:
        print(f"Error reading scan_face.html: {e}")

    # Check if the utils.py file has been updated correctly
    try:
        with open('utils.py', 'r') as f:
            content = f.read()
            
        # Check for the specific fixes
        fixes = [
            ("distance printing", "print(f\"Distance: {distance}\")" in content),
            ("loosened threshold", "distance < 0.8" in content),
            ("embedding comparison", "Stored embedding (first 5)" in content),
            ("threshold testing", "Threshold Testing" in content)
        ]
        
        print("\nChecking fixes in utils.py:")
        for fix_name, is_fixed in fixes:
            status = "✓ FIXED" if is_fixed else "✗ NOT FIXED"
            print(f"  {status}: {fix_name}")
            
        if all(is_fixed for _, is_fixed in fixes):
            print("\n✅ Python fixes have been applied successfully!")
        else:
            print("\n❌ Some Python fixes are missing.")
            
    except Exception as e:
        print(f"Error reading utils.py: {e}")
        
    # Check if the admin_auth.py file has been updated correctly
    try:
        with open('admin_auth.py', 'r') as f:
            content = f.read()
            
        # Check for the specific fixes
        fixes = [
            ("distance printing", "print(f\"Distance: {distance}\")" in content),
            ("loosened threshold", "distance > 0.8" in content),
            ("embedding comparison", "Stored embedding (first 5)" in content),
            ("threshold testing", "Threshold Testing" in content)
        ]
        
        print("\nChecking fixes in admin_auth.py:")
        for fix_name, is_fixed in fixes:
            status = "✓ FIXED" if is_fixed else "✗ NOT FIXED"
            print(f"  {status}: {fix_name}")
            
        if all(is_fixed for _, is_fixed in fixes):
            print("\n✅ Admin auth fixes have been applied successfully!")
        else:
            print("\n❌ Some admin auth fixes are missing.")
            
    except Exception as e:
        print(f"Error reading admin_auth.py: {e}")

if __name__ == "__main__":
    test_fix()
