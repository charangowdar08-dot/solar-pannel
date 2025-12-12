#!/usr/bin/env python
"""Test script to verify the Solar Panel Analyzer API"""

import sys

# Test API without external dependencies
try:
    from urllib.request import urlopen, Request
    import json
    
    print("\n" + "="*60)
    print("🧪 Testing Solar Panel Analyzer API")
    print("="*60)
    
    # Test 1: Health Check
    print("\n[Test 1] Health Check Endpoint...")
    try:
        response = urlopen('http://localhost:5000/api/health')
        data = json.loads(response.read().decode())
        print(f"✓ Status: {response.status}")
        print(f"✓ Response: {data}")
        print(f"✓ Processing Engine: {data.get('processing_engine', 'Unknown')}")
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        sys.exit(1)
    
    # Test 2: CSV Upload (using multipart form data)
    print("\n[Test 2] CSV Upload and Processing...")
    print("  Reading sample_data.csv...")
    
    try:
        # Read CSV file
        with open('sample_data.csv', 'rb') as f:
            csv_content = f.read()
        
        # Create multipart form data
        boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
        
        body = []
        body.append(f'--{boundary}'.encode())
        body.append(b'Content-Disposition: form-data; name="threshold"')
        body.append(b'')
        body.append(b'0.7')
        
        body.append(f'--{boundary}'.encode())
        body.append(b'Content-Disposition: form-data; name="file"; filename="sample_data.csv"')
        body.append(b'Content-Type: text/csv')
        body.append(b'')
        body.append(csv_content)
        body.append(f'--{boundary}--'.encode())
        body.append(b'')
        
        body_bytes = b'\r\n'.join(body)
        
        # Make request
        req = Request('http://localhost:5000/api/upload', data=body_bytes)
        req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')
        
        response = urlopen(req)
        result = json.loads(response.read().decode())
        
        print(f"✓ Upload Status: {response.status}")
        print(f"✓ Processing successful!")
        print(f"\n📊 Results Summary:")
        print(f"  • Total Panels: {result['stats']['total_panels']}")
        print(f"  • Total Plants: {result['stats']['total_plants']}")
        print(f"  • Low Efficiency Days: {result['stats']['low_efficiency_count']}")
        print(f"  • Panel Summary Records: {len(result['panel_summary'])}")
        print(f"  • Plant Summary Records: {len(result['plant_summary'])}")
        
        # Show sample data
        if result['panel_summary']:
            print(f"\n📋 Sample Panel Summary (first record):")
            first = result['panel_summary'][0]
            for key, value in first.items():
                print(f"    {key}: {value}")
        
        print("\n✓ All API tests passed!")
        
    except FileNotFoundError:
        print("✗ sample_data.csv not found in current directory")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Upload test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    print("\n" + "="*60)
    print("🎉 Solar Panel Analyzer is fully functional!")
    print("="*60)
    print("\n💡 Next Steps:")
    print("  1. Open http://localhost:3000 in your browser")
    print("  2. Upload sample_data.csv or your own CSV file")
    print("  3. Analyze solar panel efficiency and energy data")
    print("  4. Export results as CSV files")
    print("\n")
    
except Exception as e:
    print(f"Error running tests: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
