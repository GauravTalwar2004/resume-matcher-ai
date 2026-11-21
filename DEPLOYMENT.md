# 🚀 Deployment Guide: Worldwide Production

This project is fully packaged and ready to deploy worldwide. Choose any of the 4 deployment targets below:

---

## 🌟 Option 1: Streamlit Community Cloud (Easiest & Free)

The fastest way to get a live public URL (`https://your-app.streamlit.app`):

1. **Push your code to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit of ResumeMatch AI"
   git branch -M main
   git remote add origin https://github.com/<YOUR_USERNAME>/<REPO_NAME>.git
   git push -u origin main
   ```
2. **Deploy on Streamlit**:
   - Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
   - Click **"New app"**.
   - Select your repository and branch (`main`), and set Main file path to: `app.py`.
   - Click **Advanced settings...** ➔ **Secrets**, and paste:
     ```toml
     GEMINI_API_KEY = "your-gemini-api-key"
     GEMINI_MODEL = "gemini-3.1-flash-lite"
     SHOW_DEMO_SAMPLES = "false"
     ENVIRONMENT = "production"
     ```
   - Click **Deploy!** (Sample test buttons will remain completely hidden for all end users).

---

## 🚂 Option 2: Railway or Render (Modern PaaS)

### A. Deploy on Render
1. Create a free account at [render.com](https://render.com).
2. Click **New +** ➔ **Web Service** and connect your GitHub repository.
3. Render will automatically detect `render.yaml` or use:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true`
4. In **Environment Variables**, add:
   - `GEMINI_API_KEY` = `your-gemini-api-key`
   - `GEMINI_MODEL` = `gemini-3.1-flash-lite`
   - `SHOW_DEMO_SAMPLES` = `false`
   - `ENVIRONMENT` = `production`
5. Click **Create Web Service**.

### B. Deploy on Railway
1. Create an account at [railway.app](https://railway.app).
2. Click **New Project** ➔ **Deploy from GitHub repo**.
3. Railway automatically uses the included `Dockerfile`.
4. In **Variables**, add `GEMINI_API_KEY` and click **Deploy**.

---

## ☁️ Option 3: Google Cloud Run (Enterprise Serverless)

For ultra-fast global autoscaling (scales to zero when not in use):

```bash
# Authenticate with Google Cloud
gcloud auth login
gcloud config set project <YOUR_PROJECT_ID>

# Build & Deploy directly to Cloud Run
gcloud run deploy nextmove-ai \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY="your-gemini-key",GEMINI_MODEL="gemini-3.1-flash-lite",SHOW_DEMO_SAMPLES="false",ENVIRONMENT="production"
```

---

## 🐳 Option 4: Docker (Self-Hosted on Any Server)

Build and run anywhere with Docker:

```bash
# Build the image
docker build -t nextmove-ai:latest .

# Run container in production mode (clean UI without test buttons)
docker run -d -p 8501:8501 \
  -e GEMINI_API_KEY="your-key" \
  -e SHOW_DEMO_SAMPLES="false" \
  -e ENVIRONMENT="production" \
  nextmove-ai:latest
```

Open `http://localhost:8501` to access your containerized app.
