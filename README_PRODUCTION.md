# IAC Impact Story Factory - Vision 2030

A production-ready AI-powered content generation platform that transforms raw participant feedback into compelling impact stories for the Industry Academia Community.

## 🚀 Features

### Core Functionality
- **AI-Powered Story Generation**: Uses GPT-4o via LangChain to generate 3 narrative lengths (50, 200, 500 words)
- **Advanced PII Masking**: Composite approach using Regex patterns + Presidio NLP for privacy protection
- **Human-in-the-Loop Review**: Inline editor with approve/reject workflow
- **Batch Processing**: CSV upload for bulk story generation
- **Enterprise Authentication**: JWT-based auth with refresh tokens

### Technical Highlights
- **FastAPI Backend**: Modular structure with async/await patterns
- **MongoDB Atlas**: Production-ready with connection pooling and optimized indexes
- **Enterprise UI**: Premium Slate/Indigo theme with skeleton loaders
- **Prompt Gallery**: Curated templates with "Empowering, Professional, Community-focused" tone
- **Privacy First**: Consent validation and comprehensive PII protection

## 📋 System Requirements

- Python 3.8+
- MongoDB Atlas account
- OpenAI API key
- Node.js (for development tools)

## 🛠️ Setup Instructions

### 1. Environment Configuration

Create a `.env` file in `backend/`:

```env
# Database
MONGODB_URI=mongodb+srv://your-cluster.mongodb.net/iac_stories
MONGODB_DB_NAME=iac_stories

# Security
SECRET_KEY=your-super-secret-key-here

# OpenAI
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_MODEL=gpt-4o
OPENAI_TEMPERATURE=0.7

# Development
DEBUG=false
```

### 2. Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Database Initialization

```bash
python seed_db.py
```

This creates:
- Text search indexes on `raw_text` and `generated_narrative`
- Compound indexes for user queries
- Demo user: `demo@iac.org` / `demo123456`

### 4. Start the Application

```bash
# Backend
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Frontend (served from backend/static or use live server)
cd frontend
# Use any live server extension or Python's http.server
```

## 🏗️ Architecture

### Backend Structure
```
backend/
├── app/
│   ├── api/           # API routes (auth, stories)
│   ├── core/          # Database, settings, exceptions
│   ├── models/        # Pydantic schemas
│   └── services/      # Business logic (auth, PII, AI)
├── main.py            # FastAPI application entry
└── requirements.txt   # Dependencies
```

### Key Services

**StoryGenerationService**: 
- Prompt Gallery with curated templates
- GPT-4o integration via LangChain
- Tone-adjusted narratives (Empowering, Professional, Community-focused)

**PIIMaskingService**:
- Regex patterns for emails, phones, SSN, etc.
- Presidio NLP for entity recognition
- Composite masking approach

**AuthService**:
- JWT tokens with refresh mechanism
- Bcrypt password hashing
- User session management

## 📊 API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Token refresh
- `GET /api/auth/me` - Current user profile

### Stories
- `GET /api/stories/prompts` - Prompt gallery information
- `POST /api/stories` - Create single story
- `POST /api/stories/batch` - CSV batch upload
- `GET /api/stories` - List user stories
- `GET /api/stories/{id}` - Get specific story
- `PUT /api/stories/{id}` - Update story narrative
- `PUT /api/stories/{id}/review` - Approve/reject story
- `GET /api/stories/{id}/download` - Download story

## 🔒 Security Features

- **PII Protection**: Automatic masking before AI processing
- **Consent Validation**: Required for all manual data entry
- **JWT Authentication**: Secure token-based auth
- **Input Validation**: Pydantic V2 schemas
- **Rate Limiting**: Built-in retry mechanisms
- **CORS Protection**: Configurable origins

## 🎨 UI/UX Features

- **Enterprise Theme**: Slate/Indigo professional color scheme
- **Responsive Design**: Mobile-first approach
- **Skeleton Loaders**: Smooth loading states
- **Inline Editor**: Contenteditable review interface
- **Real-time Search**: Debounced story filtering
- **Status Indicators**: Visual workflow states

## 📈 Performance Optimizations

- **Database Indexes**: Optimized for text search and user queries
- **Connection Pooling**: MongoDB Atlas best practices
- **Async Operations**: Non-blocking I/O throughout
- **Caching Strategy**: Token storage and API response caching
- **Error Handling**: Comprehensive retry mechanisms

## 🧪 Testing

The system includes:
- Health check endpoint (`/health`)
- Database connectivity validation
- OpenAI API connectivity testing
- Demo user for initial testing

## 📝 CSV Batch Format

For bulk uploads, use this CSV format:

```csv
raw_text,region
"Participant completed the advanced AI workshop and implemented ML models in their organization.",North America
"Through the IAC mentorship program, this startup secured Series A funding.",Europe
```

## 🚀 Production Deployment

### Environment Variables
```env
DEBUG=false
LOG_LEVEL=INFO
ALLOWED_ORIGINS=https://your-domain.com
```

### Docker Support
```dockerfile
# Dockerfile included for containerized deployment
docker build -t iac-story-factory .
docker run -p 8000:8000 --env-file .env iac-story-factory
```

### Monitoring
- Application logs via structured logging
- Health check endpoint for load balancers
- Database connection monitoring
- OpenAI API usage tracking

## 🤝 Contributing

1. Follow the existing code structure
2. Use async/await patterns consistently
3. Implement proper error handling
4. Update tests for new features
5. Maintain the Enterprise UI theme

## 📞 Support

For technical support or questions:
- Check the health endpoint: `GET /health`
- Review application logs
- Verify environment variables
- Test with demo user credentials

---

**IAC Impact Story Factory - Transforming feedback into inspiring narratives for Vision 2030**
