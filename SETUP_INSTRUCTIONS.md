# 🚀 IAC Impact Story Factory - Setup Instructions

## ⚠️ **IMPORTANT - File Size Notice**

This project has been optimized for sharing by removing the `.venv` folder (virtual environment) which typically contains 500MB-1GB+ of Python packages.

## 📁 **What Was Removed**
- **`.venv` folder** - Virtual environment with installed packages
- **Size**: ~1GB+ removed for efficient sharing
- **Reason**: Can be easily recreated using `requirements.txt`

## 🔧 **How to Set Up the Project**

### **Step 1: Extract the ZIP File**
```bash
# Extract to your desired location
# You should see the project structure without .venv folder
```

### **Step 2: Create Virtual Environment**
```bash
# Navigate to project folder
cd GENAI

# Create new virtual environment
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# You should see (.venv) in your terminal
```

### **Step 3: Install Dependencies**
```bash
# Install all required packages
pip install -r backend/requirements.txt

# This will recreate everything that was in the removed .venv folder
```

### **Step 4: Set Up Environment Variables**
```bash
# Create .env file in backend folder
cd backend
copy .env.example .env

# Edit .env file with your actual values:
# MONGODB_URI=your_mongodb_connection_string
# SECRET_KEY=your_secret_key
# GOOGLE_API_KEY=your_gemini_api_key
```

### **Step 5: Run the Project**
```bash
# Start backend
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# In another terminal, serve frontend
cd frontend
# Use any live server or Python's http.server
python -m http.server 3000
```

## 🌐 **Access the Application**
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📋 **Project Structure After Setup**
```
GENAI/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── .env (you create this)
├── frontend/
│   └── index.html
├── .venv/ (created by setup)
├── README.md
├── HOW_TO_RUN.md
└── SETUP_INSTRUCTIONS.md (this file)
```

## 🔍 **Verification Steps**
1. Backend starts without errors
2. Frontend loads at http://localhost:3000
3. API docs accessible at http://localhost:8000/docs
4. User registration and login work
5. Story generation produces results

## 🆘 **Troubleshooting**

### **Common Issues**
- **"Module not found"**: Ensure virtual environment is activated
- **"Connection refused"**: Check if backend is running on port 8000
- **"MongoDB connection failed"**: Verify .env file has correct connection string
- **"API key invalid"**: Check Google Gemini API key in .env file

### **Get Help**
- Check `HOW_TO_RUN.md` for detailed instructions
- Review `README.md` for project overview
- Ensure all requirements are installed: `pip list`

## 🎊 **You're Ready!**

The project is now set up and ready to use. The `.venv` folder has been recreated with all necessary dependencies.

**Happy coding!** 🚀
