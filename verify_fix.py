"""
Simple verification script for the face verification fix.
"""

def verify_fix():
    print("=== Verifying Face Verification Fix ===")
    
    # Check if the app.py file has been updated correctly
    try:
        with open('app.py', 'r') as f:
            content = f.read()
            
        # Check for the specific fixes
        fixes = [
            ("user verification with face_frames", "verify_user_face(username, user_data[0], face_frames)" in content),
            ("admin verification with face_frames", "verify_user_face(username, admin_data[0], face_frames)" in content)
        ]
        
        print("Checking fixes in app.py:")
        for fix_name, is_fixed in fixes:
            status = "✓ FIXED" if is_fixed else "✗ NOT FIXED"
            print(f"  {status}: {fix_name}")
            
        if all(is_fixed for _, is_fixed in fixes):
            print("\n✅ All fixes have been applied successfully!")
            print("\nSummary of fixes:")
            print("1. Modified app.py to pass face_frames parameter to verify_user_face function")
            print("2. Fixed both user and admin face verification calls")
            print("\nThe face verification issue should now be resolved.")
        else:
            print("\n❌ Some fixes are missing. Please check the app.py file.")
            
    except Exception as e:
        print(f"Error reading app.py: {e}")

if __name__ == "__main__":
    verify_fix()
