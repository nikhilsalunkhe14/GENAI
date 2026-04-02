# 🚀 How to Run IAC Impact Story Factory

## 📋 Prerequisites
- ✅ Python 3.8+ installed
- ✅ Virtual environment created at `d:/GENAI/.venv`
- ✅ Environment variables configured in `.env` files
- ✅ MongoDB Atlas connection available

## 🔧 Step-by-Step Instructions

### Step 1: Start Backend Server

#### 🎯 Open Terminal 1
```bash
# Create new virtual environment
python -m venv .venv
# Activate virtual environment
d:/GENAI/.venv/Scripts/Activate.ps1

# Install all required packages
pip install -r backend/requirements.txt

# Navigate to backend directory
cd d:/GENAI/backend

# Start FastAPI server (IMPORTANT: use main:app, NOT app.main:app)
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Expected Output:**
```
INFO:     Will watch for changes in these directories: ['D:\\GENAI\\backend']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [XXXXX] using StatReload
```

### Step 2: Start Frontend Server

#### 🎯 Open Terminal 2 (New terminal window)
```bash
# Activate virtual environment
d:/GENAI/.venv/Scripts/Activate.ps1

# Navigate to frontend directory
cd d:/GENAI/frontend

# Start HTTP server
python -m http.server 3000
```

**Expected Output:**
```
Serving HTTP on :: port 3000 (http://[::]:3000/) ...
```

### Step 3: Access Application

#### 🌐 Open Browser
- **Frontend URL**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🔍 Verification Steps

### ✅ Check Backend Health
1. Open: http://localhost:8000/docs
2. Should see: FastAPI documentation page
3. Test: Click `/health` endpoint → Should return JSON response

### ✅ Check Frontend
1. Open: http://localhost:3000
2. Should see: Login/Register modal
3. Test: Try registering a new account

## 🚨 Common Issues & Solutions

### ❌ Error: "Could not import module 'app.main'"
**Problem**: Wrong import path
**Solution**: Use `main:app` instead of `app.main:app`
```bash
# CORRECT
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# WRONG
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### ❌ Error: "Port already in use"
**Problem**: Port 8000 or 3000 already running
**Solution**: Kill existing processes
```bash
# Find and kill processes
netstat -ano | findstr :8000
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

### ❌ Error: "Module not found"
**Problem**: Virtual environment not activated
**Solution**: Activate venv first
```bash
d:/GENAI/.venv/Scripts/Activate.ps1
```

### ❌ Error: "Environment variables not found"
**Problem**: Missing API keys
**Solution**: Check `.env` files
```bash
# Should contain:
OPENAI_API_KEY=your_gemini_api_key_here
MONGODB_URI=your_mongodb_connection_string
```

## 🎯 Quick Start Commands

### 📝 Copy-Paste These Commands

#### Terminal 1 (Backend):
```bash
d:/GENAI/.venv/Scripts/Activate.ps1
cd d:/GENAI/backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### Terminal 2 (Frontend):
```bash
d:/GENAI/.venv/Scripts/Activate.ps1
cd d:/GENAI/frontend
python -m http.server 3000
```

## 🏗️ Project Structure

```
d:/GENAI/
├── backend/
│   ├── main.py              # Main FastAPI app
│   ├── app/                # Application modules
│   ├── .env               # Environment variables
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── index.html          # Main frontend file
│   └── static/            # Static assets
├── .venv/                # Virtual environment
└── .env                  # Global environment variables
```

## 🎊 Success Indicators

### ✅ Backend is Working When:
- ✅ Green "Uvicorn running" message
- ✅ No error messages
- ✅ http://localhost:8000/docs loads
- ✅ `/health` endpoint returns JSON

### ✅ Frontend is Working When:
- ✅ "Serving HTTP on port 3000" message
- ✅ http://localhost:3000 loads
- ✅ Login/Register modal appears
- ✅ Can interact with UI

## 🚀 Ready to Use!

Once both servers are running:
1. ✅ Backend handles API calls on port 8000
2. ✅ Frontend serves UI on port 3000
3. ✅ Full application is functional
4. ✅ Users can register, login, and generate stories

---

**🎉 Your IAC Impact Story Factory is now running!**

*For issues, check the Common Issues section above.*
