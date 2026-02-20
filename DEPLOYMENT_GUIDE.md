# 🚀 Deployment Guide - Autonomous CI/CD Healing Agent

## 📋 Prerequisites

### Required Software
- **Python**: 3.11 or higher
- **Node.js**: 18.x or higher
- **Docker**: 20.10+ (for production)
- **Git**: 2.30+
- **npm**: 9.x or higher

### Required API Keys
1. **OpenAI API Key** (GPT-4 access)
   - Sign up at: https://platform.openai.com/
   - Generate API key from dashboard
   - Ensure GPT-4 access is enabled

2. **GitHub Personal Access Token**
   - Go to: https://github.com/settings/tokens
   - Generate new token (classic)
   - Required scopes: `repo`, `workflow`, `read:org`

## 🛠️ Local Development Setup

### Step 1: Clone Repository
```bash
git clone https://github.com/your-username/RIFT-26.git
cd RIFT-26
```

### Step 2: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
OPENAI_API_KEY=sk-your-openai-api-key-here
GITHUB_TOKEN=ghp_your-github-token-here
MAX_ITERATIONS=5
TIMEOUT_MINUTES=30
DOCKER_ENABLED=false
LOG_LEVEL=INFO
EOF

# Run backend server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: **http://localhost:8000**

### Step 3: Frontend Setup

```bash
# Open new terminal
cd frontend  # or root directory if frontend is there

# Install dependencies
npm install

# Create .env file (if needed)
cat > .env << EOF
VITE_API_URL=http://localhost:8000
VITE_OPENAI_API_KEY=sk-your-openai-api-key-here
EOF

# Run frontend development server
npm run dev
```

Frontend will be available at: **http://localhost:8081**

### Step 4: Verify Installation

1. **Check Backend Health**
```bash
curl http://localhost:8000/health
# Expected: {"status":"ok","agent":"online","timestamp":"..."}
```

2. **Check Frontend**
   - Open browser: http://localhost:8081
   - You should see the landing page

3. **Test API Endpoint**
```bash
curl -X POST http://localhost:8000/run-agent \
  -H "Content-Type: application/json" \
  -d '{
    "repo_url": "https://github.com/test/repo",
    "team_name": "TestTeam",
    "leader_name": "TestLeader"
  }'
```

## 🐳 Docker Deployment

### Option 1: Docker Compose (Recommended)

```bash
# Create docker-compose.yml in root directory
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - GITHUB_TOKEN=${GITHUB_TOKEN}
      - MAX_ITERATIONS=5
      - TIMEOUT_MINUTES=30
      - DOCKER_ENABLED=true
    volumes:
      - ./backend:/app
      - /var/run/docker.sock:/var/run/docker.sock
    restart: unless-stopped

  frontend:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8081:80"
    environment:
      - VITE_API_URL=http://backend:8000
    depends_on:
      - backend
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    restart: unless-stopped

networks:
  default:
    name: cicd-healing-network
EOF

# Create .env file in root
cat > .env << EOF
OPENAI_API_KEY=sk-your-openai-api-key-here
GITHUB_TOKEN=ghp_your-github-token-here
EOF

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Option 2: Individual Docker Containers

**Backend:**
```bash
cd backend

# Build image
docker build -t cicd-healing-backend .

# Run container
docker run -d \
  --name cicd-backend \
  -p 8000:8000 \
  -e OPENAI_API_KEY=sk-your-key \
  -e GITHUB_TOKEN=ghp-your-token \
  -v /var/run/docker.sock:/var/run/docker.sock \
  cicd-healing-backend
```

**Frontend:**
```bash
# Build image
docker build -t cicd-healing-frontend .

# Run container
docker run -d \
  --name cicd-frontend \
  -p 8081:80 \
  -e VITE_API_URL=http://localhost:8000 \
  cicd-healing-frontend
```

## ☁️ Cloud Deployment

### AWS Deployment (EC2 + Docker)

```bash
# 1. Launch EC2 instance (Ubuntu 22.04, t3.medium or larger)

# 2. SSH into instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# 3. Install Docker
sudo apt update
sudo apt install -y docker.io docker-compose
sudo usermod -aG docker ubuntu
sudo systemctl enable docker
sudo systemctl start docker

# 4. Clone repository
git clone https://github.com/your-username/RIFT-26.git
cd RIFT-26

# 5. Set environment variables
nano .env
# Add your API keys

# 6. Deploy with Docker Compose
docker-compose up -d

# 7. Configure security group
# Allow inbound: 8000 (API), 8081 (Frontend), 22 (SSH)
```

### Heroku Deployment

**Backend (Heroku):**
```bash
# Install Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Login
heroku login

# Create app
heroku create cicd-healing-backend

# Set environment variables
heroku config:set OPENAI_API_KEY=sk-your-key
heroku config:set GITHUB_TOKEN=ghp-your-token

# Deploy
git subtree push --prefix backend heroku main

# View logs
heroku logs --tail
```

**Frontend (Vercel):**
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel --prod

# Set environment variables in Vercel dashboard
# VITE_API_URL=https://your-backend-url.herokuapp.com
```

### Google Cloud Platform (Cloud Run)

```bash
# Install gcloud CLI
# https://cloud.google.com/sdk/docs/install

# Authenticate
gcloud auth login

# Set project
gcloud config set project your-project-id

# Build and deploy backend
cd backend
gcloud builds submit --tag gcr.io/your-project-id/cicd-backend
gcloud run deploy cicd-backend \
  --image gcr.io/your-project-id/cicd-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY=sk-your-key,GITHUB_TOKEN=ghp-your-token

# Build and deploy frontend
cd ..
gcloud builds submit --tag gcr.io/your-project-id/cicd-frontend
gcloud run deploy cicd-frontend \
  --image gcr.io/your-project-id/cicd-frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## 🔧 Configuration

### Backend Configuration (`backend/.env`)
```env
# Required
OPENAI_API_KEY=sk-...                 # OpenAI API key
GITHUB_TOKEN=ghp_...                  # GitHub personal access token

# Optional
MAX_ITERATIONS=5                      # Max healing iterations
TIMEOUT_MINUTES=30                    # Max execution time
DOCKER_ENABLED=true                   # Enable Docker sandbox
LOG_LEVEL=INFO                        # DEBUG, INFO, WARNING, ERROR
REDIS_URL=redis://localhost:6379     # Redis connection (optional)
DATABASE_URL=sqlite:///./app.db      # Database URL (optional)
```

### Frontend Configuration (`.env`)
```env
VITE_API_URL=http://localhost:8000   # Backend API URL
VITE_OPENAI_API_KEY=sk-...           # OpenAI API key (for chatbot)
```

## 📊 Monitoring & Logging

### View Backend Logs
```bash
# Development
tail -f backend/logs/app.log

# Docker
docker logs -f cicd-backend

# Docker Compose
docker-compose logs -f backend
```

### Health Checks
```bash
# Backend health
curl http://localhost:8000/health

# Check API docs
open http://localhost:8000/docs
```

### Performance Monitoring
```bash
# Install monitoring tools (optional)
pip install prometheus-client
pip install grafana-api

# Access metrics
curl http://localhost:8000/metrics
```

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v --cov=agents --cov=utils
```

### Frontend Tests
```bash
npm run test
```

### Integration Tests
```bash
# Test full pipeline
curl -X POST http://localhost:8000/run-agent \
  -H "Content-Type: application/json" \
  -d @test-payload.json
```

## 🔒 Security Best Practices

1. **Never commit API keys**
   - Use `.env` files (already in `.gitignore`)
   - Use environment variables in production

2. **Use HTTPS in production**
   - Configure SSL certificates
   - Use reverse proxy (Nginx, Caddy)

3. **Implement rate limiting**
   - Already configured in FastAPI
   - Adjust limits in `main.py`

4. **Docker security**
   - Run containers as non-root user
   - Limit resource usage
   - Use security scanning tools

5. **API authentication**
   - Add JWT tokens for production
   - Implement API key validation

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.11+

# Check dependencies
pip list

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check port availability
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows
```

### Frontend won't start
```bash
# Clear cache
rm -rf node_modules package-lock.json
npm install

# Check Node version
node --version  # Should be 18+

# Try different port
npm run dev -- --port 3000
```

### Docker issues
```bash
# Restart Docker
sudo systemctl restart docker

# Clean up
docker system prune -a

# Check logs
docker logs cicd-backend
```

### API connection errors
```bash
# Check CORS settings in backend/main.py
# Verify API URL in frontend .env
# Check firewall rules
```

## 📈 Performance Optimization

1. **Backend**
   - Use Redis for caching
   - Enable async processing
   - Optimize Docker images

2. **Frontend**
   - Enable code splitting
   - Use CDN for static assets
   - Implement lazy loading

3. **Database**
   - Add indexes
   - Use connection pooling
   - Implement caching layer

## 🎯 Production Checklist

- [ ] Environment variables configured
- [ ] API keys secured
- [ ] HTTPS enabled
- [ ] Rate limiting configured
- [ ] Logging enabled
- [ ] Monitoring setup
- [ ] Backup strategy in place
- [ ] Error tracking (Sentry, etc.)
- [ ] Load balancing configured
- [ ] Auto-scaling enabled
- [ ] Security audit completed
- [ ] Performance testing done

## 📞 Support

- **Documentation**: See `ARCHITECTURE.md`
- **Issues**: GitHub Issues
- **Email**: support@example.com

---

**Last Updated**: 2026-02-19
**Version**: 1.0.0
