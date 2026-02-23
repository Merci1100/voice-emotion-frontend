# 🚀 Deployment Guide - Voice Emotion Classifier

## Quick Deployment Options

### 1. Render (Recommended - Free Tier Available)

**Steps:**

1. Push your code to GitHub
2. Go to [Render Dashboard](https://dashboard.render.com/)
3. Click "New +" → "Web Service"
4. Connect your GitHub repository
5. Configure:
   - **Name**: voice-emotion-api
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: Free

6. Add Environment Variables:
   ```
   FLASK_ENV=production
   SECRET_KEY=your-random-secret-key-here
   ```

7. Click "Create Web Service"

**Frontend Deployment:**
- Deploy React app to Render Static Site or Vercel
- Update API_URL in React component to your Render backend URL

---

### 2. Railway (Easy & Fast)

**Steps:**

1. Install Railway CLI:
   ```bash
   npm install -g @railway/cli
   ```

2. Login and deploy:
   ```bash
   railway login
   railway init
   railway up
   ```

3. Set environment variables:
   ```bash
   railway variables set FLASK_ENV=production
   railway variables set SECRET_KEY=your-secret-key
   ```

4. Get your deployment URL:
   ```bash
   railway domain
   ```

---

### 3. Heroku

**Steps:**

1. Install Heroku CLI:
   ```bash
   # macOS
   brew tap heroku/brew && brew install heroku

   # Ubuntu
   curl https://cli-assets.heroku.com/install.sh | sh
   ```

2. Login and create app:
   ```bash
   heroku login
   heroku create voice-emotion-classifier
   ```

3. Add buildpack:
   ```bash
   heroku buildpacks:add --index 1 heroku/python
   ```

4. Set environment variables:
   ```bash
   heroku config:set FLASK_ENV=production
   heroku config:set SECRET_KEY=$(openssl rand -hex 32)
   ```

5. Deploy:
   ```bash
   git push heroku main
   ```

6. Open app:
   ```bash
   heroku open
   ```

---

### 4. Docker Deployment (Any Platform)

**Build and run locally:**
```bash
docker build -t voice-emotion-api .
docker run -p 5000:5000 voice-emotion-api
```

**Using Docker Compose:**
```bash
docker-compose up -d
```

**Deploy to Docker Hub:**
```bash
# Login
docker login

# Tag image
docker tag voice-emotion-api yourusername/voice-emotion-api:latest

# Push
docker push yourusername/voice-emotion-api:latest
```

**Deploy to any cloud with Docker:**
- AWS ECS
- Google Cloud Run
- Azure Container Instances
- DigitalOcean App Platform

---

### 5. Google Cloud Run (Serverless)

**Steps:**

1. Install Google Cloud SDK:
   ```bash
   curl https://sdk.cloud.google.com | bash
   ```

2. Initialize and authenticate:
   ```bash
   gcloud init
   gcloud auth login
   ```

3. Build and deploy:
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT-ID/voice-emotion-api
   gcloud run deploy voice-emotion-api \
     --image gcr.io/PROJECT-ID/voice-emotion-api \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

---

### 6. AWS Elastic Beanstalk

**Steps:**

1. Install EB CLI:
   ```bash
   pip install awsebcli
   ```

2. Initialize and deploy:
   ```bash
   eb init -p python-3.10 voice-emotion-api
   eb create voice-emotion-env
   eb open
   ```

---

### 7. DigitalOcean App Platform

**Steps:**

1. Go to [DigitalOcean Apps](https://cloud.digitalocean.com/apps)
2. Click "Create App"
3. Connect GitHub repository
4. Configure:
   - **Type**: Web Service
   - **Build Command**: `pip install -r requirements.txt`
   - **Run Command**: `gunicorn --bind :$PORT app:app`

5. Add environment variables
6. Click "Create Resources"

---

## Frontend Deployment

### Option 1: Vercel (Recommended for React)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
cd frontend
vercel
```

### Option 2: Netlify

```bash
# Install Netlify CLI
npm install -g netlify-cli

# Deploy
cd frontend
netlify deploy --prod
```

### Option 3: GitHub Pages

```bash
# Add homepage to package.json
"homepage": "https://yourusername.github.io/voice-emotion-frontend"

# Install gh-pages
npm install --save-dev gh-pages

# Add deploy scripts to package.json
"predeploy": "npm run build",
"deploy": "gh-pages -d build"

# Deploy
npm run deploy
```

---

## Environment Variables Setup

### Backend Variables:
```bash
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your-secret-key-change-this
PORT=5000
CORS_ORIGINS=https://your-frontend-domain.com
```

### Frontend Variables:
Create `.env.production`:
```bash
REACT_APP_API_URL=https://your-backend-api-url.com/api
```

---

## Post-Deployment Checklist

✅ **Backend:**
- [ ] API is accessible via HTTPS
- [ ] Health endpoint returns 200 OK
- [ ] CORS configured for frontend domain
- [ ] Environment variables set
- [ ] Logs are being captured

✅ **Frontend:**
- [ ] API_URL points to production backend
- [ ] Microphone permissions work
- [ ] File upload works
- [ ] All emotions display correctly
- [ ] Mobile responsive

✅ **Security:**
- [ ] HTTPS enabled
- [ ] API keys secured
- [ ] File upload size limits set
- [ ] Rate limiting configured
- [ ] Error messages don't expose system info

---

## Monitoring & Logs

### View logs on different platforms:

**Render:**
```bash
# Via dashboard or CLI
render logs
```

**Railway:**
```bash
railway logs
```

**Heroku:**
```bash
heroku logs --tail
```

**Docker:**
```bash
docker logs voice-emotion-backend -f
```

---

## Scaling Considerations

### For Production:

1. **Add Redis for caching:**
   ```bash
   pip install redis flask-caching
   ```

2. **Implement rate limiting:**
   ```bash
   pip install flask-limiter
   ```

3. **Use CDN for frontend:**
   - Cloudflare
   - AWS CloudFront
   - Fastly

4. **Database for history:**
   - PostgreSQL (Render, Railway)
   - MongoDB Atlas
   - Firebase

5. **Background jobs:**
   - Celery + Redis
   - AWS SQS
   - Google Cloud Tasks

---

## Troubleshooting

### Common Issues:

**1. CORS Error:**
```python
# In app.py, update CORS config:
CORS(app, origins=["https://your-frontend-domain.com"])
```

**2. File Upload Size:**
```python
# Add to app.py:
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
```

**3. Cold Start Issues:**
- Use keep-alive pings
- Consider serverless warmers
- Upgrade to always-on instance

**4. Memory Issues:**
```python
# Optimize librosa loading:
audio, sr = librosa.load(file, sr=22050, duration=3.0)
```

---

## Performance Optimization

1. **Enable Gzip compression:**
   ```python
   from flask_compress import Compress
   Compress(app)
   ```

2. **Add caching headers:**
   ```python
   @app.after_request
   def add_header(response):
       response.cache_control.max_age = 300
       return response
   ```

3. **Use connection pooling**
4. **Implement request queuing**
5. **Add health check monitoring**

---

## Cost Estimates (Monthly)

| Platform | Free Tier | Paid Tier |
|----------|-----------|-----------|
| Render | ✅ 750 hrs | $7/month |
| Railway | ✅ $5 credit | $5+ usage |
| Heroku | ❌ | $7/dyno |
| Vercel (Frontend) | ✅ Unlimited | $20/month |
| Google Cloud Run | ✅ 2M requests | Pay as you go |

---

## Need Help?

- Check logs first
- Review this guide
- Test locally with Docker
- Join our Discord community
- Open GitHub issue

**Happy Deploying! 🚀**
