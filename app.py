from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import librosa
import io
import pickle
import warnings
from datetime import datetime
import os

warnings.filterwarnings('ignore')

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Emotion labels
EMOTIONS = ['neutral', 'calm', 'happy', 'sad', 'angry', 'fearful', 'disgust', 'surprised']

# Global model variable
emotion_model = None

def load_model():
    """Load the pre-trained emotion classification model"""
    global emotion_model
    try:
        # In production, load your actual trained model
        # emotion_model = pickle.load(open('models/emotion_model.pkl', 'rb'))
        print("Model loaded successfully (using demo mode)")
    except Exception as e:
        print(f"Warning: Could not load model - {e}")
        print("Running in demo mode")

def extract_features(audio_data, sr=22050):
    """
    Extract audio features for emotion classification
    Features: MFCC, Chroma, Mel Spectrogram, Spectral Contrast, Tonnetz
    """
    try:
        # Extract MFCC features
        mfccs = np.mean(librosa.feature.mfcc(y=audio_data, sr=sr, n_mfcc=40).T, axis=0)
        
        # Extract Chroma features
        chroma = np.mean(librosa.feature.chroma_stft(y=audio_data, sr=sr).T, axis=0)
        
        # Extract Mel Spectrogram
        mel = np.mean(librosa.feature.melspectrogram(y=audio_data, sr=sr).T, axis=0)
        
        # Extract Spectral Contrast
        contrast = np.mean(librosa.feature.spectral_contrast(y=audio_data, sr=sr).T, axis=0)
        
        # Extract Tonnetz
        tonnetz = np.mean(librosa.feature.tonnetz(y=librosa.effects.harmonic(audio_data), sr=sr).T, axis=0)
        
        # Concatenate all features
        features = np.hstack([mfccs, chroma, mel, contrast, tonnetz])
        
        return features
    except Exception as e:
        print(f"Error extracting features: {e}")
        return None

def predict_emotion(features):
    """
    Predict emotion from extracted features
    Returns probabilities for all emotions
    """
    # Demo mode: Generate realistic-looking probabilities
    # In production, replace with: emotion_model.predict_proba([features])[0]
    
    # Simulate some dominant emotion with variation
    probabilities = np.random.dirichlet(np.ones(8) * 0.5)
    
    # Make one emotion more dominant
    dominant_idx = np.random.randint(0, 8)
    probabilities[dominant_idx] *= 2.5
    
    # Normalize
    probabilities = probabilities / probabilities.sum()
    
    return probabilities

@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'active',
        'message': 'Voice Emotion Classifier API',
        'version': '1.0.0',
        'endpoints': {
            'classify': '/api/classify',
            'health': '/health'
        }
    })

@app.route('/health')
def health():
    """Health check for deployment"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/classify', methods=['POST'])
def classify_emotion():
    """
    Classify emotion from audio file
    Expects: multipart/form-data with 'audio' file and optional 'language' parameter
    Returns: JSON with emotion probabilities
    """
    try:
        # Check if audio file is present
        if 'audio' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No audio file provided'
            }), 400
        
        audio_file = request.files['audio']
        language = request.form.get('language', 'english')
        
        # Read audio file
        audio_bytes = audio_file.read()
        
        # Load audio with librosa
        audio_data, sr = librosa.load(io.BytesIO(audio_bytes), sr=22050, duration=3.0)
        
        # Extract features
        features = extract_features(audio_data, sr)
        
        if features is None:
            return jsonify({
                'success': False,
                'error': 'Failed to extract audio features'
            }), 500
        
        # Predict emotion
        probabilities = predict_emotion(features)
        
        # Prepare response
        emotion_results = []
        for emotion, prob in zip(EMOTIONS, probabilities):
            emotion_results.append({
                'emotion': emotion,
                'probability': float(prob * 100),  # Convert to percentage
                'confidence': float(prob)
            })
        
        # Sort by probability
        emotion_results.sort(key=lambda x: x['probability'], reverse=True)
        
        # Get dominant emotion
        dominant_emotion = emotion_results[0]
        
        response = {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'language': language,
            'dominant_emotion': {
                'name': dominant_emotion['emotion'],
                'probability': dominant_emotion['probability']
            },
            'all_emotions': emotion_results,
            'audio_info': {
                'duration': float(len(audio_data) / sr),
                'sample_rate': sr,
                'samples': len(audio_data)
            }
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/batch-classify', methods=['POST'])
def batch_classify():
    """
    Classify multiple audio files in batch
    Expects: JSON with array of base64 encoded audio files
    """
    try:
        data = request.get_json()
        audio_files = data.get('audio_files', [])
        
        if not audio_files:
            return jsonify({
                'success': False,
                'error': 'No audio files provided'
            }), 400
        
        results = []
        
        for idx, audio_data in enumerate(audio_files):
            # Process each audio file
            # This is a simplified version - implement actual batch processing
            results.append({
                'index': idx,
                'status': 'processed',
                'message': 'Batch processing not fully implemented in demo'
            })
        
        return jsonify({
            'success': True,
            'total_files': len(audio_files),
            'results': results
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/emotions', methods=['GET'])
def get_emotions():
    """Get list of supported emotions"""
    return jsonify({
        'success': True,
        'emotions': EMOTIONS,
        'total': len(EMOTIONS)
    })

if __name__ == '__main__':
    load_model()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
