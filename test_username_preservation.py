#!/usr/bin/env python3
"""
Test script to verify username preservation including numbers.
This script tests if usernames with numbers are correctly preserved.
"""

import os
import sys
sys.path.append('.')

from utils import save_face_encoding, load_face_encodings
import numpy as np

def test_username_preservation():
    """Test that usernames with numbers are preserved correctly."""
    
    # Test usernames with numbers
    test_usernames = ["hello1", "user123", "test99", "admin2023"]
    
    print("Testing username preservation...")
    print("=" * 50)
    
    for username in test_usernames:
        # Create a dummy encoding
        dummy_encoding = np.array([0.1, 0.2, 0.3, 0.4, 0.5])
        
        # Save encoding
        save_face_encoding(username, dummy_encoding)
        
        # Load encoding
        loaded_encoding = load_face_encodings(username)
        
        # Check if files exist with correct names
        encoding_path = f"encodings/{username}.npy"
        file_exists = os.path.exists(encoding_path)
        
        print(f"Username: {username}")
        print(f"  Encoding file exists: {file_exists}")
        print(f"  File path: {encoding_path}")
        print(f"  Encoding loaded successfully: {loaded_encoding is not None}")
        
        if loaded_encoding is not None:
            print(f"  Encoding shape: {loaded_encoding.shape}")
        
        print("-" * 30)
    
    print("Test completed!")

if __name__ == "__main__":
    test_username_preservation()
