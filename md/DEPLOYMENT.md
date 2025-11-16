# Deployment Guide

Complete guide for deploying the Multi-Channel Voice Assistant in various environments.

## Table of Contents
1. [Local Development](#local-development)
2. [Production Deployment](#production-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Cloud Deployment](#cloud-deployment)
5. [Channel-Specific Setup](#channel-specific-setup)
6. [Monitoring & Maintenance](#monitoring--maintenance)

---

## Local Development

### Prerequisites
```bash
# Install Python 3.10+
python --version  # Should be 3.10 or higher

# Install FFmpeg
# Windows (with chocolatey):
choco install ffmpeg

# Linux:
sudo apt-get install ffmpeg

# Mac:
brew install ffmpeg

# Install Ollama
# Download from https://ollama.ai/
ollama serve
ollama pull llama3
```

### Setup Steps

1. **Clone and Install**
   ```bash
   cd voice_assistant_telegram_coqui_whispercpp_with_static
   python -m venv venv
   
   # Windows:
   venv\Scripts\activate
   
   # Linux/Mac:
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   ```bash
   # Create .env file
   cp .env.example .env
   
   # Edit .env with your settings
   # Minimum required:
   # - OLLAMA_BASE=http://localhost:11434
   # - TELEGRAM_BOT_TOKEN (if using Telegram)
   ```

3. **Run Application**
   ```bash
   # Using run script (recommended)
   python run.py --mode all
   
   # Or directly
   python app.py
   
   # Or with uvicorn
   uvicorn app:app --reload --port 8000
   ```

4. **Access Application**
   - Web UI: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Health: http://localhost:8000/health

---

## Production Deployment

### Server Requirements
- **OS**: Ubuntu 20.04+ or similar Linux
- **CPU**: 4+ cores
- **RAM**: 16GB minimum
- **Disk**: 50GB SSD
- **Network**: Public IP with ports 80, 443 open

### Step 1: Server Setup

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install dependencies
sudo apt-get install -y \
    python3.10 \
    python3.10-venv \
    python3-pip \
    ffmpeg \
    nginx \
    certbot \
    python3-certbot-nginx \
    git

# Install Ollama
curl https://ollama.ai/install.sh | sh
```

### Step 2: Application Setup

```bash
# Create app user
sudo useradd -m -s /bin/bash voicebot
sudo su - voicebot

# Clone repository
git clone <your-repo-url> voice-assistant
cd voice-assistant

# Create virtual environment
python3.10 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn
```

### Step 3: Configuration

```bash
# Create production .env
cat > .env << EOF
ENVIRONMENT=production
DEBUG=False
LOG_LEVEL=INFO

OLLAMA_BASE=http://localhost:11434
OLLAMA_MODEL=llama3

TELEGRAM_ENABLED=True
TELEGRAM_BOT_TOKEN=your_token_here

FB_ENABLED=True
FB_PAGE_ACCESS_TOKEN=your_token_here
FB_VERIFY_TOKEN=your_verify_token
FB_APP_SECRET=your_secret

WEB_ENABLED=True
WEB_HOST=0.0.0.0
WEB_PORT=8000

SECRET_KEY=$(openssl rand -hex 32)
EOF

# Set permissions
chmod 600 .env
```

### Step 4: Systemd Service

```bash
# Exit to root user
exit

# Create systemd service
sudo tee /etc/systemd/system/voice-assistant.service << EOF
[Unit]
Description=Voice Assistant Application
After=network.target

[Service]
Type=notify
User=voicebot
Group=voicebot
WorkingDirectory=/home/voicebot/voice-assistant
Environment="PATH=/home/voicebot/voice-assistant/venv/bin"

ExecStart=/home/voicebot/voice-assistant/venv/bin/gunicorn \\
    app:app \\
    -w 4 \\
    -k uvicorn.workers.UvicornWorker \\
    --bind 0.0.0.0:8000 \\
    --timeout 120 \\
    --log-level info

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable voice-assistant
sudo systemctl start voice-assistant

# Check status
sudo systemctl status voice-assistant
```

### Step 5: Ollama Service

```bash
# Create Ollama service
sudo tee /etc/systemd/system/ollama.service << EOF
[Unit]
Description=Ollama Service
After=network.target

[Service]
Type=simple
User=voicebot
ExecStart=/usr/local/bin/ollama serve
Environment="OLLAMA_HOST=127.0.0.1:11434"
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Start Ollama
sudo systemctl enable ollama
sudo systemctl start ollama

# Pull model
sudo -u voicebot ollama pull llama3
```

### Step 6: Nginx Configuration

```bash
# Create nginx config
sudo tee /etc/nginx/sites-available/voice-assistant << EOF
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 50M;

    # Web interface
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    # WebSocket support
    location /ws/ {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host \$host;
        proxy_read_timeout 86400;
    }

    # API endpoints
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }

    # Webhooks
    location /webhook/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/voice-assistant /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 7: SSL Certificate

```bash
# Get SSL certificate
sudo certbot --nginx -d your-domain.com

# Test auto-renewal
sudo certbot renew --dry-run
```

---

## Docker Deployment

### Option 1: Docker Compose (Recommended)

```bash
# Clone repository
git clone <your-repo-url> voice-assistant
cd voice-assistant

# Create .env file
nano .env
# Add your configuration

# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Option 2: Manual Docker

```bash
# Build image
docker build -t voice-assistant .

# Run container
docker run -d \
  --name voice-assistant \
  -p 8000:8000 \
  -e TELEGRAM_BOT_TOKEN=your_token \
  -e OLLAMA_BASE=http://host.docker.internal:11434 \
  -v $(pwd)/tmp_files:/app/tmp_files \
  -v $(pwd)/memory_store.json:/app/memory_store.json \
  --restart unless-stopped \
  voice-assistant

# View logs
docker logs -f voice-assistant
```

### Docker with Ollama

```bash
# Start Ollama container
docker run -d \
  --name ollama \
  -p 11434:11434 \
  -v ollama-data:/root/.ollama \
  --restart unless-stopped \
  ollama/ollama

# Pull model
docker exec ollama ollama pull llama3

# Update voice-assistant to use ollama container
docker run -d \
  --name voice-assistant \
  -p 8000:8000 \
  --link ollama:ollama \
  -e OLLAMA_BASE=http://ollama:11434 \
  voice-assistant
```

---

## Cloud Deployment

### AWS EC2

1. **Launch EC2 Instance**
   - AMI: Ubuntu 22.04
   - Instance Type: t3.xlarge or larger
   - Storage: 50GB gp3
   - Security Group: Allow 80, 443, 22

2. **Setup**
   ```bash
   # SSH into instance
   ssh -i your-key.pem ubuntu@your-ec2-ip
   
   # Follow Production Deployment steps above
   ```

3. **Use Elastic IP**
   - Allocate Elastic IP
   - Associate with instance
   - Update DNS records

### Google Cloud Platform

1. **Create VM Instance**
   ```bash
   gcloud compute instances create voice-assistant \
     --machine-type=n1-standard-4 \
     --image-family=ubuntu-2204-lts \
     --image-project=ubuntu-os-cloud \
     --boot-disk-size=50GB \
     --tags=http-server,https-server
   ```

2. **Setup Firewall**
   ```bash
   gcloud compute firewall-rules create allow-http \
     --allow tcp:80 --target-tags http-server
   
   gcloud compute firewall-rules create allow-https \
     --allow tcp:443 --target-tags https-server
   ```

3. **Deploy Application**
   ```bash
   # SSH into instance
   gcloud compute ssh voice-assistant
   
   # Follow Production Deployment steps
   ```

### DigitalOcean

1. **Create Droplet**
   - Image: Ubuntu 22.04
   - Plan: 4GB RAM / 2 CPUs
   - Data center: Closest to users

2. **Deploy**
   ```bash
   # SSH into droplet
   ssh root@your-droplet-ip
   
   # Follow Production Deployment steps
   ```

### Heroku (Limited Support)

**Note**: Heroku free tier is discontinued. Use paid plans.

```bash
# Install Heroku CLI
# Create Heroku app
heroku create your-app-name

# Set buildpack
heroku buildpacks:set heroku/python

# Configure environment
heroku config:set OLLAMA_BASE=your_ollama_url
heroku config:set TELEGRAM_BOT_TOKEN=your_token

# Deploy
git push heroku main

# Scale
heroku ps:scale web=1
```

---

## Channel-Specific Setup

### Telegram Bot

1. **Create Bot**
   - Open Telegram, search @BotFather
   - Send `/newbot`
   - Follow instructions
   - Copy bot token

2. **Configure**
   ```env
   TELEGRAM_ENABLED=True
   TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrs
   ```

3. **Webhook Setup (Optional)**
   ```env
   TELEGRAM_USE_WEBHOOK=True
   TELEGRAM_WEBHOOK_URL=https://your-domain.com/webhook/telegram/your_token
   ```
   
   ```bash
   # Set webhook
   curl -X POST "https://api.telegram.org/bot<TOKEN>/setWebhook" \
     -d "url=https://your-domain.com/webhook/telegram/<TOKEN>"
   ```

### Facebook Messenger

1. **Create Facebook App**
   - Go to https://developers.facebook.com/
   - Create New App → Business
   - Add Messenger product

2. **Create Facebook Page**
   - Go to https://facebook.com/pages/create
   - Create business page

3. **Generate Token**
   - In Facebook App → Messenger → Settings
   - Select your page
   - Generate token
   - Copy Page Access Token

4. **Configure Webhook**
   ```env
   FB_ENABLED=True
   FB_PAGE_ACCESS_TOKEN=your_page_token
   FB_VERIFY_TOKEN=your_custom_verify_token
   FB_APP_SECRET=your_app_secret
   ```

5. **Setup Webhook**
   - In Facebook App → Messenger → Settings
   - Add Callback URL: `https://your-domain.com/webhook/facebook`
   - Verify Token: (match your FB_VERIFY_TOKEN)
   - Subscribe to: `messages`, `messaging_postbacks`

6. **Subscribe Page**
   ```bash
   curl -X POST "https://graph.facebook.com/v18.0/me/subscribed_apps" \
     -d "access_token=<PAGE_ACCESS_TOKEN>"
   ```

### Web Interface

- Automatically available at root URL
- No additional setup required
- Customize `static/web/index.html` if needed

---

## Monitoring & Maintenance

### Logging

```bash
# View application logs
sudo journalctl -u voice-assistant -f

# View nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Docker logs
docker logs -f voice-assistant
```

### Health Monitoring

```bash
# Check health endpoint
curl http://localhost:8000/health

# Check status
curl http://localhost:8000/api/status
```

### Backup

```bash
# Backup conversation data
sudo -u voicebot tar -czf backup-$(date +%Y%m%d).tar.gz \
  /home/voicebot/voice-assistant/memory_store.json \
  /home/voicebot/voice-assistant/conversations.json

# Automate with cron
sudo crontab -e
# Add: 0 2 * * * /path/to/backup-script.sh
```

### Updates

```bash
# Pull latest code
sudo -u voicebot -i
cd voice-assistant
git pull

# Update dependencies
source venv/bin/activate
pip install -r requirements.txt --upgrade

# Restart service
sudo systemctl restart voice-assistant
```

### Performance Tuning

1. **Increase Workers**
   ```bash
   # Edit systemd service
   sudo nano /etc/systemd/system/voice-assistant.service
   # Change: -w 4 to -w 8 (for 8 workers)
   
   sudo systemctl daemon-reload
   sudo systemctl restart voice-assistant
   ```

2. **Enable GPU**
   ```env
   WHISPER_DEVICE=cuda
   ```

3. **Use whisper.cpp**
   ```bash
   # Install whisper.cpp
   git clone https://github.com/ggerganov/whisper.cpp
   cd whisper.cpp
   make
   ./models/download-ggml-model.sh base
   
   # Configure
   WHISPER_CPP_BIN=/path/to/whisper.cpp/main
   WHISPER_CPP_MODEL=/path/to/models/ggml-base.bin
   ```

### Troubleshooting

1. **Service Won't Start**
   ```bash
   sudo systemctl status voice-assistant
   sudo journalctl -u voice-assistant -n 100
   ```

2. **Ollama Connection Issues**
   ```bash
   curl http://localhost:11434/api/version
   sudo systemctl status ollama
   ```

3. **Memory Issues**
   ```bash
   # Check memory usage
   free -h
   
   # Reduce workers or upgrade server
   ```

4. **Telegram Not Responding**
   ```bash
   # Check bot token
   curl https://api.telegram.org/bot<TOKEN>/getMe
   
   # Check logs
   sudo journalctl -u voice-assistant | grep telegram
   ```

---

## Security Checklist

- [ ] HTTPS enabled with valid SSL certificate
- [ ] Firewall configured (UFW/iptables)
- [ ] SSH key-based authentication only
- [ ] Regular security updates
- [ ] Strong passwords and tokens
- [ ] Rate limiting enabled
- [ ] Webhook signatures verified
- [ ] Minimal exposed ports
- [ ] Regular backups
- [ ] Monitoring in place

---

## Production Checklist

- [ ] Environment set to production
- [ ] Debug mode disabled
- [ ] All tokens and secrets in environment variables
- [ ] SSL/HTTPS configured
- [ ] Systemd services enabled
- [ ] Nginx configured and running
- [ ] Monitoring setup
- [ ] Backup system in place
- [ ] Log rotation configured
- [ ] Resource limits set
- [ ] Health checks passing
- [ ] Documentation updated

---

For additional help, see:
- [Architecture Documentation](ARCHITECTURE.md)
- [Main README](README_NEW.md)
- API Docs: http://your-domain.com/docs
