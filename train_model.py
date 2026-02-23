"""
Emotion Classification Model Training Script
Trains a machine learning model to classify emotions from speech audio
"""

import numpy as np
import librosa
import os
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
import pickle
import warnings

warnings.filterwarnings('ignore')

# Emotion labels
EMOTIONS = {
    'neutral': 0,
    'calm': 1,
    'happy': 2,
    'sad': 3,
    'angry': 4,
    'fearful': 5,
    'disgust': 6,
    'surprised': 7
}

def extract_features(file_path, duration=9.0):
    """
    Extract comprehensive audio features for emotion classification
    
    Args:
        file_path: Path to audio file
        duration: Duration to analyze (default 3 seconds)
    
    Returns:
        Feature vector as numpy array
    """
    try:
        # Load audio file
        audio, sr = librosa.load(file_path, duration=duration, sr=22050)
        
        # Extract MFCC features (40 coefficients)
        mfccs = np.mean(librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=40).T, axis=0)
        
        # Extract Chroma features
        chroma = np.mean(librosa.feature.chroma_stft(y=audio, sr=sr).T, axis=0)
        
        # Extract Mel Spectrogram
        mel = np.mean(librosa.feature.melspectrogram(y=audio, sr=sr).T, axis=0)
        
        # Extract Spectral Contrast
        contrast = np.mean(librosa.feature.spectral_contrast(y=audio, sr=sr).T, axis=0)
        
        # Extract Tonnetz (Tonal Centroid Features)
        harmonic = librosa.effects.harmonic(audio)
        tonnetz = np.mean(librosa.feature.tonnetz(y=harmonic, sr=sr).T, axis=0)
        
        # Extract Zero Crossing Rate
        zcr = np.mean(librosa.feature.zero_crossing_rate(audio).T, axis=0)
        
        # Extract Spectral Centroid
        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=audio, sr=sr).T, axis=0)
        
        # Extract Spectral Rolloff
        spectral_rolloff = np.mean(librosa.feature.spectral_rolloff(y=audio, sr=sr).T, axis=0)
        
        # Concatenate all features
        features = np.hstack([
            mfccs, 
            chroma, 
            mel, 
            contrast, 
            tonnetz,
            zcr,
            spectral_centroid,
            spectral_rolloff
        ])
        
        return features
    
    except Exception as e:
        print(f"Error extracting features from {file_path}: {e}")
        return None

def load_dataset(dataset_path):
    """
    Load audio dataset and extract features
    
    Expected directory structure:
    dataset_path/
        neutral/
            audio1.wav
            audio2.wav
        happy/
            audio1.wav
            audio2.wav
        ... (other emotion folders)
    
    Args:
        dataset_path: Path to dataset directory
    
    Returns:
        X: Feature matrix
        y: Labels
    """
    X = []
    y = []
    
    for emotion_folder in os.listdir(dataset_path):
        emotion_path = os.path.join(dataset_path, emotion_folder)
        
        if not os.path.isdir(emotion_path):
            continue
        
        emotion = emotion_folder.lower()
        
        if emotion not in EMOTIONS:
            print(f"Skipping unknown emotion: {emotion}")
            continue
        
        emotion_label = EMOTIONS[emotion]
        
        print(f"Processing {emotion} files...")
        
        for audio_file in os.listdir(emotion_path):
            if not audio_file.endswith(('.wav', '.mp3', '.flac')):
                continue
            
            file_path = os.path.join(emotion_path, audio_file)
            features = extract_features(file_path)
            
            if features is not None:
                X.append(features)
                y.append(emotion_label)
    
    return np.array(X), np.array(y)

def train_model(X_train, y_train, X_test, y_test):
    """
    Train MLP Classifier for emotion classification
    
    Args:
        X_train, y_train: Training data and labels
        X_test, y_test: Test data and labels
    
    Returns:
        Trained model and scaler
    """
    # Normalize features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Initialize MLP Classifier
    model = MLPClassifier(
        hidden_layer_sizes=(512, 256, 128),
        activation='relu',
        solver='adam',
        alpha=0.0001,
        batch_size='auto',
        learning_rate='adaptive',
        learning_rate_init=0.001,
        max_iter=500,
        random_state=42,
        early_stopping=True,
        validation_fraction=0.1,
        n_iter_no_change=20,
        verbose=True
    )
    
    print("Training model...")
    model.fit(X_train_scaled, y_train)
    
    # Evaluate model
    train_score = model.score(X_train_scaled, y_train)
    test_score = model.score(X_test_scaled, y_test)
    
    print(f"\nTraining Accuracy: {train_score * 100:.2f}%")
    print(f"Test Accuracy: {test_score * 100:.2f}%")
    
    return model, scaler

def save_model(model, scaler, model_path='models/emotion_model.pkl', scaler_path='models/scaler.pkl'):
    """Save trained model and scaler"""
    os.makedirs('models', exist_ok=True)
    
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    
    with open(scaler_path, 'wb') as f:
        pickle.dump(scaler, f)
    
    print(f"\nModel saved to {model_path}")
    print(f"Scaler saved to {scaler_path}")

def main():
    """Main training pipeline"""
    print("=" * 60)
    print("Voice Emotion Classification - Model Training")
    print("=" * 60)
    
    # Set your dataset path here
    # Download datasets like RAVDESS, TESS, SAVEE, or CREMA-D
    dataset_path = "dataset"  # Change this to your actual dataset path
    
    if not os.path.exists(dataset_path):
        print(f"\nError: Dataset path '{dataset_path}' not found!")
        print("\nTo train the model:")
        print("1. Download an emotion speech dataset (RAVDESS, TESS, etc.)")
        print("2. Organize it in folders by emotion name")
        print("3. Update the dataset_path variable in this script")
        print("\nFor demo purposes, the API will use random predictions.")
        return
    
    # Load dataset
    print(f"\nLoading dataset from: {dataset_path}")
    X, y = load_dataset(dataset_path)
    
    if len(X) == 0:
        print("Error: No data loaded. Check dataset path and structure.")
        return
    
    print(f"\nDataset loaded: {len(X)} samples")
    print(f"Feature dimension: {X.shape[1]}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    
    # Train model
    model, scaler = train_model(X_train, y_train, X_test, y_test)
    
    # Save model
    save_model(model, scaler)
    
    print("\n" + "=" * 60)
    print("Training completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()
