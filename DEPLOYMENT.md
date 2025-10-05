# Deployment Guide

This guide covers deploying the Personal Research Assistant to various environments.

## Development Deployment

### Local Development
For local development with hot reloading:

```bash
# Terminal 1: Backend with auto-reload
cd backend
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Frontend with hot reloading
cd frontend  
npm run dev
```

### Docker Development (Optional)
Create `docker-compose.yml` for containerized development:

```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./backend:/app
      - ./uploads:/app/uploads
      - ./vector_store:/app/vector_store
    
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    volumes:
      - ./frontend:/app
    depends_on:
      - backend
```

## Production Deployment

### Backend Production Setup

#### 1. Production Server (Ubuntu/Debian)

**Install Dependencies:**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.9+
sudo apt install python3 python3-pip python3-venv -y

# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Install Nginx (optional, for reverse proxy)
sudo apt install nginx -y
```

**Setup Application:**
```bash
# Clone repository
git clone <your-repo-url>
cd research-assistant/backend

# Install dependencies
poetry install --no-dev

# Configure environment
cp .env.example .env
# Edit .env with production values
```

**Production Environment Variables:**
```env
# Production settings
DEBUG=false
HOST=0.0.0.0
PORT=8000

# OpenAI API
OPENAI_API_KEY=your_production_api_key

# Database (consider PostgreSQL for production)
DATABASE_URL=postgresql://user:password@localhost/research_db

# Storage (consider cloud storage)
UPLOAD_DIR=/var/app/uploads
VECTOR_STORE_DIR=/var/app/vector_store

# Security
ALLOWED_ORIGINS_STR=https://yourdomain.com
```

**Run with Gunicorn:**
```bash
# Install Gunicorn
poetry add gunicorn

# Run production server
poetry run gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

**Systemd Service (Ubuntu):**
Create `/etc/systemd/system/research-assistant.service`:
```ini
[Unit]
Description=Research Assistant API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/research-assistant/backend
Environment=PATH=/var/www/research-assistant/backend/.venv/bin
ExecStart=/var/www/research-assistant/backend/.venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Start the service:
```bash
sudo systemctl enable research-assistant
sudo systemctl start research-assistant
```

#### 2. Nginx Configuration (Optional)
Create `/etc/nginx/sites-available/research-assistant`:
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    # API proxy
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Frontend static files
    location / {
        root /var/www/research-assistant/frontend/dist;
        try_files $uri $uri/ /index.html;
    }
    
    # File upload size limit
    client_max_body_size 10M;
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/research-assistant /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Frontend Production Setup

#### 1. Build for Production
```bash
cd frontend

# Install dependencies
npm ci

# Build production bundle
npm run build

# The dist/ folder contains the built files
```

#### 2. Serve Static Files
Option 1: Serve with Nginx (recommended):
```nginx
# Add to your nginx config
location / {
    root /var/www/research-assistant/frontend/dist;
    try_files $uri $uri/ /index.html;
    
    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

Option 2: Serve with Node.js:
```bash
# Install serve
npm install -g serve

# Serve the built files
serve -s dist -p 3000
```

## Cloud Deployment

### AWS Deployment

#### 1. Backend on EC2
```bash
# Launch EC2 instance (Ubuntu 20.04+)
# Configure security groups (ports 22, 80, 443, 8000)

# Follow production setup steps above
# Consider using AWS RDS for PostgreSQL
# Use AWS S3 for file storage
```

#### 2. Frontend on S3 + CloudFront
```bash
# Build the frontend
npm run build

# Upload to S3 bucket
aws s3 sync dist/ s3://your-bucket-name --delete

# Configure CloudFront distribution
# Set up custom domain with Route 53
```

#### 3. Environment Configuration
Use AWS Systems Manager Parameter Store or Secrets Manager:
```python
# In app/core/config.py
import boto3

def get_secret(secret_name):
    session = boto3.session.Session()
    client = session.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return response['SecretString']

# Use in Settings class
openai_api_key: str = Field(default_factory=lambda: get_secret("openai-api-key"))
```

### Heroku Deployment

#### 1. Backend Setup
Create `Procfile` in backend directory:
```
web: gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:$PORT
```

Create `runtime.txt`:
```
python-3.11.0
```

Deploy:
```bash
# Install Heroku CLI
# Login to Heroku
heroku login

# Create app
heroku create your-app-name-api

# Set environment variables
heroku config:set OPENAI_API_KEY=your_key_here
heroku config:set DEBUG=false

# Deploy
git subtree push --prefix backend heroku main
```

#### 2. Frontend on Vercel/Netlify
For Vercel:
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy from frontend directory
cd frontend
vercel

# Set environment variables in Vercel dashboard
```

### Docker Deployment

#### 1. Backend Dockerfile
Create `backend/Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install Poetry
RUN pip install poetry

# Copy dependencies
COPY pyproject.toml poetry.lock ./
RUN poetry config virtualenvs.create false \
  && poetry install --no-dev

# Copy application
COPY . .

# Create directories
RUN mkdir -p uploads vector_store

EXPOSE 8000

CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8000"]
```

#### 2. Frontend Dockerfile
Create `frontend/Dockerfile`:
```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### 3. Docker Compose Production
```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - DATABASE_URL=postgresql://postgres:password@db:5432/research_db
    volumes:
      - uploads:/app/uploads
      - vector_store:/app/vector_store
    depends_on:
      - db
      
  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
      
  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=research_db
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  uploads:
  vector_store:
  postgres_data:
```

## Database Migration

For production, consider PostgreSQL:

1. **Install PostgreSQL adapter:**
```bash
poetry add psycopg2-binary
```

2. **Update database URL:**
```env
DATABASE_URL=postgresql://username:password@localhost/research_assistant
```

3. **Migration script (if needed):**
```python
# scripts/migrate_to_postgres.py
import sqlite3
import psycopg2
# Migration logic here
```

## Monitoring and Logging

### 1. Application Logging
Configure structured logging in production:
```python
# app/core/logging.py
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'message': record.getMessage(),
            'module': record.module,
        }
        return json.dumps(log_entry)
```

### 2. Health Checks
Implement comprehensive health checks:
```python
# app/api/health.py
@router.get("/health/detailed")
async def detailed_health_check():
    checks = {
        "database": check_database_connection(),
        "vector_store": check_vector_store(),
        "openai": check_openai_api(),
        "disk_space": check_disk_space(),
    }
    return {
        "status": "healthy" if all(checks.values()) else "unhealthy",
        "checks": checks,
        "timestamp": datetime.utcnow().isoformat()
    }
```

### 3. Metrics (Optional)
Consider adding Prometheus metrics:
```bash
poetry add prometheus-client
```

## Security Considerations

### 1. API Security
- Implement rate limiting
- Add API key authentication
- Use HTTPS in production
- Validate all inputs
- Sanitize file uploads

### 2. Environment Security
- Use secrets management
- Restrict file permissions
- Keep dependencies updated
- Monitor for vulnerabilities

### 3. Network Security
- Configure firewalls
- Use VPN for database access
- Implement proper CORS policies
- Use CDN for static assets

## Backup Strategy

### 1. Database Backups
```bash
# PostgreSQL backup
pg_dump research_assistant > backup_$(date +%Y%m%d).sql

# Automated backup script
#!/bin/bash
BACKUP_DIR="/var/backups/research-assistant"
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump research_assistant | gzip > "$BACKUP_DIR/db_backup_$DATE.sql.gz"
```

### 2. File Storage Backups
```bash
# Backup uploads and vector store
tar -czf backup_files_$(date +%Y%m%d).tar.gz uploads/ vector_store/

# Sync to cloud storage (AWS S3)
aws s3 sync uploads/ s3://your-backup-bucket/uploads/
aws s3 sync vector_store/ s3://your-backup-bucket/vector_store/
```

## Performance Optimization

### 1. Backend Optimization
- Use connection pooling for database
- Implement caching (Redis)
- Optimize vector store queries
- Use async processing for large files

### 2. Frontend Optimization
- Enable gzip compression
- Use CDN for static assets
- Implement lazy loading
- Optimize bundle size

## Troubleshooting Production Issues

### Common Issues:
1. **Out of memory**: Increase server resources or optimize chunk sizes
2. **Slow queries**: Add database indexes, optimize vector store
3. **File upload errors**: Check disk space and permissions
4. **API timeouts**: Increase timeout values, optimize processing

### Debugging:
```bash
# Check application logs
journalctl -u research-assistant -f

# Monitor system resources
htop
df -h

# Check nginx logs
tail -f /var/log/nginx/error.log
```

This deployment guide should cover most scenarios. Adjust based on your specific requirements and infrastructure.