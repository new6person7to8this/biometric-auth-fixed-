import requests
import sys

def test_quick_access():
    try:
        # Test the quick access route
        response = requests.get('http://localhost:5000/quick-access/hello1', allow_redirects=False)
        print(f"Status Code: {response.status_code}")
        print(f"Headers: {dict(response.headers)}")
        
        if response.status_code == 302:
            print("✅ Quick access route is working - redirecting as expected")
            print(f"Redirect location: {response.headers.get('Location', 'Not found')}")
        else:
            print("❌ Quick access route may have issues")
            print(f"Response text: {response.text}")
            
        # Test if we can access the dashboard after quick access
        session = requests.Session()
        dashboard_response = session.get('http://localhost:5000/quick-access/hello1')
        print(f"\nDashboard access status: {dashboard_response.status_code}")
        
        if "dashboard" in dashboard_response.url.lower() or dashboard_response.status_code == 200:
            print("✅ Successfully redirected to dashboard")
        else:
            print("❌ Dashboard access failed")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Flask server. Make sure it's running on localhost:5000")
    except Exception as e:
        print(f"❌ Error testing quick access: {e}")

if __name__ == "__main__":
    test_quick_access()
