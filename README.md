# CI/CD Healing Agent

Autonomous multi-agent system that automatically detects, classifies, and fixes test failures in GitHub repositories.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker Desktop (running)
- GitHub Personal Access Token
- OpenAI API Key
- Clerk Account (for authentication)

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd RIFT-26
```

2. **Install dependencies**
```bash
# Frontend
npm install

# Backend
cd backend
pip install -r requirements.txt
cd ..
```

3. **Configure environment variables**

Create `.env` in root:
```env
VITE_CLERK_PUBLISHABLE_KEY=your_clerk_publishable_key
VITE_API_URL=http://localhost:8000
```

Create `backend/.env`:
```env
GITHUB_TOKEN=your_github_token
OPENAI_API_KEY=your_openai_api_key
DATABASE_URL=sqlite:///./cicd_healing.db
```

4. **Run the application**
```bash
# Build frontend
npm run build

# Start backend (serves both frontend and API)
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

5. **Access the application**
- Frontend + Backend: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## 📁 Project Structure

```
RIFT-26/
├── src/                          # Frontend React application
│   ├── components/               # Reusable UI components
│   ├── pages/                    # Page components
│   │   ├── LandingNew.tsx       # Landing page
│   │   ├── LoginNew.tsx         # Login page
│   │   ├── SignUpNew.tsx        # Signup page
│   │   └── DashboardNew.tsx     # Main dashboard
│   ├── context/                  # React context providers
│   └── hooks/                    # Custom React hooks
├── backend/                      # FastAPI backend
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── models.py            # Database models
│   │   ├── schemas.py           # Pydantic schemas
│   │   └── services/            # Business logic
│   │       ├── agent_orchestrator.py  # LangGraph workflow
│   │       ├── docker_service.py      # Docker test execution
│   │       ├── git_service.py         # Git operations
│   │       ├── error_parser.py        # Error classification
│   │       └── scoring_service.py     # Scoring algorithm
│   └── agents/                   # Individual AI agents
├── dist/                         # Production build (served by backend)
└── README.md                     # This file
```

## 🎨 Features

### Landing Page (/)
- Beautiful hero section with gradient background
- Feature showcase
- Authentication-aware navigation
- Sign In/Sign Up buttons

### Authentication (/login, /signup)
- Clerk-powered authentication
- Email & password login
- Google & GitHub OAuth
- Automatic redirect to dashboard

### Dashboard (/dashboard)
- Protected route (requires authentication)
- Run healing agent on any GitHub repository
- Real-time progress updates via WebSocket
- View results: fixes, scores, timeline
- Download results as JSON

## 🤖 How It Works

1. **Clone Repository**: Automatically clones the target GitHub repo
2. **Detect Project Type**: Identifies Python or Node.js projects
3. **Run Tests**: Executes tests in isolated Docker containers
4. **Classify Errors**: AI agent categorizes bugs (syntax, logic, imports, etc.)
5. **Generate Fixes**: GPT-4 generates minimal code fixes
6. **Apply & Test**: Commits fixes to new branch and re-runs tests
7. **Iterate**: Repeats up to 5 times until tests pass
8. **Score**: Calculates final score based on speed and efficiency

## 🎯 Scoring System

- **Base Score**: 100 points
- **Speed Bonus**: +10 if execution < 5 minutes
- **Efficiency Penalty**: -2 per commit above 20
- **Final Score**: Base + Speed Bonus - Efficiency Penalty (min: 0)

## 🔧 API Endpoints

### Health Check
```bash
GET /health
```

### Run Agent
```bash
POST /run-agent
Content-Type: application/json

{
  "repository_url": "https://github.com/owner/repo",
  "team_name": "DevTeam",
  "team_leader": "Alice"
}
```

### WebSocket Updates
```bash
WS /ws/run/{run_id}
```

## 🎨 Color Scheme

- **Dark Navy**: `#0A1929` (Primary background)
- **Navy Light**: `#132F4C` (Cards, borders)
- **Cyan**: `#00D9FF` (Primary accent, buttons)
- **White**: `#FFFFFF` (Primary text)
- **Gray**: `#8B9AA8` (Secondary text)

## 📚 Technical Documentation

### Backend Services

- **AGENT_ORCHESTRATOR_DOCS.md**: LangGraph workflow details
- **DOCKER_SERVICE_DOCS.md**: Docker container management
- **GIT_SERVICE_DOCS.md**: Git operations and branch management
- **ERROR_PARSER_DOCS.md**: Error classification logic
- **SCORING_SERVICE_DOCS.md**: Scoring algorithm details
- **WEBSOCKET_DOCS.md**: Real-time updates implementation
- **BRANCH_NAMER_DOCS.md**: Branch naming conventions
- **DATABASE_SETUP.md**: SQLite database schema

### Architecture

- **ARCHITECTURE.md**: System architecture overview
- **API_DOCUMENTATION.md**: Complete API reference
- **DEPLOYMENT_GUIDE.md**: Production deployment instructions

## 🔐 Security

- All tests run in isolated Docker containers
- No privileged access
- Network isolation (network_mode='none')
- Memory limits (512MB)
- Timeout protection (120 seconds)
- Protected branches (main, master, develop, production)

## 🐛 Troubleshooting

### Backend won't start
- Check Python version: `python --version` (should be 3.11+)
- Verify environment variables in `backend/.env`
- Check if port 8000 is available

### Frontend build fails
- Clear node_modules: `rm -rf node_modules && npm install`
- Check Node version: `node --version` (should be 18+)

### Docker errors
- Ensure Docker Desktop is running
- Check Docker daemon: `docker ps`

### Authentication issues
- Verify Clerk keys in `.env`
- Check Clerk dashboard for configuration

## 📝 License

MIT License - See LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📞 Support

For issues and questions:
- Check API docs: http://localhost:8000/docs
- Review backend logs in terminal
- Check browser console for frontend errors

---

Built with ❤️ using React, FastAPI, LangGraph, and Clerk
