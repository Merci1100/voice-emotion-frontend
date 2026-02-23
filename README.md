# 🎙️ Voice Emotion Classifier - Full Stack Project

A cutting-edge full-stack application for real-time emotion classification from voice using deep learning and modern web technologies.

## 🌟 Features

- **Real-time Emotion Detection**: Classify 8 different emotions from voice
- **Modern UI**: Glassmorphism design with dark mode aesthetics
- **Audio Visualization**: Real-time waveform display
- **Dual Language Support**: English and Hindi interfaces
- **Session History**: Track recent predictions with timestamps
- **RESTful API**: Clean, documented API endpoints
- **Production Ready**: Docker containerization and deployment configs

## 🎯 Supported Emotions

1. Neutral 😐
2. Calm 😌
3. Happy 😊
4. Sad 😢
5. Angry 😠
6. Fearful 😨
7. Disgust 🤢
8. Surprised 😲

## 🏗️ Architecture

```
voice-emotion-classifier/
├── backend/                 # Python Flask API
│   ├── app.py              # Main Flask application
│   ├── train_model.py      # Model training script
│   ├── requirements.txt    # Python dependencies
│   ├── Dockerfile          # Docker configuration
│   └── models/             # Trained model storage
└── frontend/               # React application
    └── voice-emotion-classifier.jsx
```

## 🚀 Quick Start

### Backend Setup

1. **Clone and navigate to backend directory**
```bash
cd voice-emotion-backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configurations
```

5. **Run the development server**
```bash
python app.py
```

The API will be available at `http://localhost:5000`

### Frontend Setup

1. **Create React app** (if starting fresh)
```bash
npx create-react-app voice-emotion-frontend
cd voice-emotion-frontend
```

2. **Install dependencies**
```bash
npm install lucide-react
```

3. **Copy the React component**
- Copy `voice-emotion-classifier.jsx` to `src/App.js`

4. **Update API endpoint**
In the React component, update the API URL:
```javascript
const API_URL = 'http://localhost:5000/api';
```

5. **Start development server**
```bash
npm start
```

The app will open at `http://localhost:3000`

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Manual Docker Build

```bash
# Build image
docker build -t voice-emotion-backend .

# Run container
docker run -p 5000:5000 voice-emotion-backend
```

## 📡 API Documentation

### Base URL
```
http://localhost:5000
```

### Endpoints

#### 1. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-02-13T10:30:00"
}
```

#### 2. Classify Emotion
```http
POST /api/classify
Content-Type: multipart/form-data
```

**Parameters:**
- `audio` (file): Audio file (WAV, MP3, FLAC)
- `language` (string, optional): "english" or "hindi"

**Response:**
```json
{
  "success": true,
  "timestamp": "2024-02-13T10:30:00",
  "language": "english",
  "dominant_emotion": {
    "name": "happy",
    "probability": 78.5
  },
  "all_emotions": [
    {
      "emotion": "happy",
      "probability": 78.5,
      "confidence": 0.785
    },
    ...
  ],
  "audio_info": {
    "duration": 3.0,
    "sample_rate": 22050,
    "samples": 66150
  }
}
```

#### 3. Get Supported Emotions
```http
GET /api/emotions
```

**Response:**
```json
{
  "success": true,
  "emotions": ["neutral", "calm", "happy", "sad", "angry", "fearful", "disgust", "surprised"],
  "total": 8
}
```

## 🎓 Training Your Own Model

### 1. Prepare Dataset

Organize your audio dataset in this structure:
```
dataset/
├── neutral/
│   ├── audio1.wav
│   └── audio2.wav
├── happy/
│   ├── audio1.wav
│   └── audio2.wav
├── sad/
│   ├── audio1.wav
│   └── audio2.wav
└── ... (other emotions)
```

**Recommended Datasets:**
- [RAVDESS](https://zenodo.org/record/1188976) - Emotional speech and song
- [TESS](https://tspace.library.utoronto.ca/handle/1807/24487) - Toronto emotional speech set
- [SAVEE](http://kahlan.eps.surrey.ac.uk/savee/) - Surrey Audio-Visual Expressed Emotion
- [CREMA-D](https://github.com/CheyneyComputerScience/CREMA-D) - Crowd-sourced emotional multimodal actors

### 2. Train the Model

```bash
python train_model.py
```

This will:
- Extract audio features (MFCC, Chroma, Mel, etc.)
- Train an MLP neural network
- Save the model to `models/emotion_model.pkl`
- Save the scaler to `models/scaler.pkl`

### 3. Update API to Use Trained Model

In `app.py`, uncomment the model loading line:
```python
def load_model():
    global emotion_model
    emotion_model = pickle.load(open('models/emotion_model.pkl', 'rb'))
```

## 🌐 Production Deployment

### Deploy to Railway

1. **Install Railway CLI**
```bash
npm install -g @railway/cli
```

2. **Login and deploy**
```bash
railway login
railway init
railway up
```

### Deploy to Render

1. Create a new Web Service on [Render](https://render.com)
2. Connect your GitHub repository
3. Use these settings:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --bind 0.0.0.0:$PORT app:app`

### Deploy to Heroku

1. **Install Heroku CLI**
```bash
heroku login
```

2. **Create and deploy**
```bash
heroku create your-app-name
git push heroku main
```

3. **Add Procfile** (already configured)
```
web: gunicorn app:app
```

### Environment Variables for Production

Set these in your deployment platform:
```
FLASK_ENV=production
SECRET_KEY=your-production-secret-key
CORS_ORIGINS=https://your-frontend-domain.com
```

## 🔧 Frontend Integration

Update your React component to connect to the backend:

```javascript
const handleRecordingComplete = async (audioBlob) => {
  const formData = new FormData();
  formData.append('audio', audioBlob, 'recording.wav');
  formData.append('language', language);

  try {
    const response = await fetch('http://localhost:5000/api/classify', {
      method: 'POST',
      body: formData
    });
    
    const data = await response.json();
    
    if (data.success) {
      updateEmotions(data.all_emotions);
      addToHistory(data.dominant_emotion);
    }
  } catch (error) {
    console.error('Error classifying emotion:', error);
  }
};
```

## 📊 Performance Optimization

### Backend
- Use Gunicorn with multiple workers
- Implement request caching
- Optimize audio processing pipeline
- Use asynchronous tasks for batch processing

### Frontend
- Lazy load components
- Implement debouncing for API calls
- Use React.memo for expensive components
- Optimize audio visualization rendering

## 🛠️ Tech Stack

### Backend
- **Framework**: Flask 3.0
- **ML Library**: scikit-learn
- **Audio Processing**: librosa
- **Server**: Gunicorn
- **Containerization**: Docker

### Frontend
- **Framework**: React 18
- **Styling**: Tailwind CSS
- **Icons**: Lucide React
- **Audio**: Web Audio API

## 📝 Testing

### Test the API with curl

```bash
# Health check
curl http://localhost:5000/health

# Classify emotion
curl -X POST -F "audio=@test.wav" -F "language=english" \
  http://localhost:5000/api/classify
```

### Test with Python

```python
import requests

url = 'http://localhost:5000/api/classify'
files = {'audio': open('test.wav', 'rb')}
data = {'language': 'english'}

response = requests.post(url, files=files, data=data)
print(response.json())
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- librosa library for audio processing
- scikit-learn for machine learning
- React and Tailwind CSS communities
- Public emotion speech datasets (RAVDESS, TESS, etc.)

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Email: support@example.com

---

**Built with ❤️ using Python, Flask, React, and AI**
