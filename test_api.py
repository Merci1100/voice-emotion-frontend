"""
Test script for Voice Emotion Classifier API
"""

import requests
import json
import io
import numpy as np
from scipy.io import wavfile
import warnings

warnings.filterwarnings('ignore')

# API Configuration
BASE_URL = "http://localhost:5000"

def create_test_audio(duration=3, sample_rate=22050):
    """Generate a test audio signal"""
    t = np.linspace(0, duration, int(sample_rate * duration))
    # Create a simple sine wave
    frequency = 440  # A4 note
    audio = np.sin(2 * np.pi * frequency * t)
    # Convert to int16
    audio = (audio * 32767).astype(np.int16)
    return audio, sample_rate

def test_health():
    """Test health endpoint"""
    print("\n" + "="*60)
    print("Testing Health Endpoint")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_home():
    """Test home endpoint"""
    print("\n" + "="*60)
    print("Testing Home Endpoint")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_get_emotions():
    """Test get emotions endpoint"""
    print("\n" + "="*60)
    print("Testing Get Emotions Endpoint")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/api/emotions")
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Supported Emotions: {data.get('emotions')}")
        print(f"Total: {data.get('total')}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_classify_emotion():
    """Test emotion classification endpoint"""
    print("\n" + "="*60)
    print("Testing Emotion Classification")
    print("="*60)
    
    try:
        # Create test audio
        print("Generating test audio...")
        audio, sr = create_test_audio()
        
        # Save to BytesIO
        buffer = io.BytesIO()
        wavfile.write(buffer, sr, audio)
        buffer.seek(0)
        
        # Prepare request
        files = {
            'audio': ('test.wav', buffer, 'audio/wav')
        }
        data = {
            'language': 'english'
        }
        
        print("Sending request to API...")
        response = requests.post(
            f"{BASE_URL}/api/classify",
            files=files,
            data=data
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\nSuccess: {result.get('success')}")
            print(f"Timestamp: {result.get('timestamp')}")
            print(f"Language: {result.get('language')}")
            
            dominant = result.get('dominant_emotion', {})
            print(f"\nDominant Emotion: {dominant.get('name')}")
            print(f"Probability: {dominant.get('probability'):.2f}%")
            
            print("\nAll Emotions:")
            for emotion in result.get('all_emotions', [])[:5]:
                print(f"  {emotion['emotion']}: {emotion['probability']:.2f}%")
            
            audio_info = result.get('audio_info', {})
            print(f"\nAudio Info:")
            print(f"  Duration: {audio_info.get('duration'):.2f}s")
            print(f"  Sample Rate: {audio_info.get('sample_rate')} Hz")
            
            return True
        else:
            print(f"Error: {response.json()}")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_error_handling():
    """Test error handling with invalid request"""
    print("\n" + "="*60)
    print("Testing Error Handling")
    print("="*60)
    
    try:
        # Send request without audio file
        response = requests.post(f"{BASE_URL}/api/classify")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 400
    except Exception as e:
        print(f"Error: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("VOICE EMOTION CLASSIFIER - API TEST SUITE")
    print("="*60)
    
    results = {
        'Health Check': test_health(),
        'Home Endpoint': test_home(),
        'Get Emotions': test_get_emotions(),
        'Classify Emotion': test_classify_emotion(),
        'Error Handling': test_error_handling()
    }
    
    print("\n" + "="*60)
    print("TEST RESULTS SUMMARY")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    total = len(results)
    passed = sum(results.values())
    
    print(f"\nTotal Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success Rate: {(passed/total)*100:.1f}%")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    print("Starting API tests...")
    print("Make sure the Flask server is running at http://localhost:5000")
    
    try:
        run_all_tests()
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
