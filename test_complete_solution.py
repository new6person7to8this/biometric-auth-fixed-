#!/usr/bin/env python3
"""
Complete test script for the biometric authentication bypass solution
"""

import requests
import sys
import time

def test_flask_server():
    """Test if Flask server is running"""
    try:
        response = requests.get('http://localhost:5000', timeout=5)
        print(f"✅ Flask server is running (Status: {response.status_code})")
        return True
    except requests.exceptions.ConnectionError:
        print("❌ Flask server is not running. Please start it with: python app.py")
        return False
    except Exception as e:
        print(f"❌ Error connecting to Flask server: {e}")
        return False

def test_quick_access_route():
    """Test the quick access bypass route"""
    try:
        # Test the quick access route for hello1 user
        response = requests.get('http://localhost:5000/quick-access/hello1', allow_redirects=False, timeout=5)
        
        if response.status_code == 302:
            redirect_location = response.headers.get('Location', '')
            if 'user-dashboard' in redirect_location:
                print("✅ Quick access route works - redirects to user dashboard")
                return True
            else:
                print(f"⚠️  Quick access redirects but not to dashboard: {redirect_location}")
                return False
        else:
            print(f"❌ Quick access route returned status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing quick access route: {e}")
        return False

def test_dashboard_access():
    """Test if we can access the dashboard after quick access"""
    try:
        session = requests.Session()
        
        # First, use quick access to set up session
        response1 = session.get('http://localhost:5000/quick-access/hello1', timeout=5)
        
        if response1.status_code == 200 and 'dashboard' in response1.url.lower():
            print("✅ Successfully accessed user dashboard via quick access")
            return True
        elif 'Welcome back, hello1' in response1.text or 'dashboard' in response1.text.lower():
            print("✅ Dashboard content loaded successfully")
            return True
        else:
            print(f"⚠️  Dashboard access unclear - Status: {response1.status_code}")
            print(f"Final URL: {response1.url}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing dashboard access: {e}")
        return False

def main():
    print("🧪 Testing Biometric Authentication Bypass Solution")
    print("=" * 60)
    
    # Test 1: Flask server
    if not test_flask_server():
        print("\n❌ Cannot proceed without Flask server running")
        sys.exit(1)
    
    # Test 2: Quick access route
    print("\n🔍 Testing quick access bypass route...")
    quick_access_works = test_quick_access_route()
    
    # Test 3: Dashboard access
    print("\n🔍 Testing dashboard access...")
    dashboard_works = test_dashboard_access()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY:")
    print(f"   Flask Server: ✅ Running")
    print(f"   Quick Access: {'✅ Working' if quick_access_works else '❌ Failed'}")
    print(f"   Dashboard Access: {'✅ Working' if dashboard_works else '❌ Failed'}")
    
    if quick_access_works and dashboard_works:
        print("\n🎉 SUCCESS: Bypass solution is working correctly!")
        print("\n📝 How to use:")
        print("   1. Navigate to: http://localhost:5000/quick-access/hello1")
        print("   2. Or click 'Skip to Dashboard' button on face scan page")
        print("   3. You'll be logged in as 'hello1' and redirected to dashboard")
    else:
        print("\n⚠️  Some tests failed. Check the Flask server and routes.")
    
    return quick_access_works and dashboard_works

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
