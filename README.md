# PCDS Chatbot

A comprehensive chatbot application for Polytechnic College of Davao Del Sur (PCDS) built with Django, featuring AI-powered responses, FAQ management, and real-time chat capabilities.

## Features

- 🤖 AI-powered chatbot using Ollama and Llama models
- 💬 Real-time chat with WebSocket support
- 📚 Comprehensive FAQ management system
- 👥 User authentication and profiles
- 📊 Chat analytics and feedback system
- 🔒 Secure API endpoints
- 📱 Responsive Bootstrap 5 UI
- 🐳 Docker containerization
- 📈 Prometheus monitoring
- 📊 Grafana dashboards
- 🔄 Automated testing and CI/CD
- 🚀 Production-ready deployment scripts

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Ollama
- Redis (optional, for caching)
- PostgreSQL (optional, for production)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-org/pcds-chatbot.git
   cd pcds-chatbot
   ```

2. **Run the automated setup:**
   ```bash
   chmod +x scripts/setup.sh
   ./scripts/setup.sh
   ```

3. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run the application:**
   ```bash
   python manage.py runserver
   ```

5. **Access the application:**
   - Web interface: http://localhost:8000
   - Admin panel: http://localhost:8000/admin
   - API documentation: http://localhost:8000/api/docs/

## Project Structure

```
pcds-chatbot/
├── chatbot/                    # Main Django project
├── accounts/                   # User authentication app
├── chat/                       # Chat functionality app
├── faq/                        # FAQ management app
├── ai_module/                  # AI integration app
├── templates/                  # HTML templates
├── static/                     # Static files (CSS, JS, images)
├── scripts/                    # Utility scripts
├── tests/                      # Test suite
├── deployment/                 # Deployment configurations
├── docker/                     # Docker configurations
├── monitoring/                 # Monitoring setup
├── docs/                       # Documentation
├── requirements/               # Python dependencies
└── data/                       # Sample data and fixtures
```

## Configuration

### Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
# Django Configuration
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DATABASE_URL=sqlite:///db.sqlite3

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# AI Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3:8b

# Redis
REDIS_URL=redis://localhost:6379/0

# Monitoring
SENTRY_DSN=your-sentry-dsn
```

### Ollama Setup

1. **Install Ollama:**
   ```bash
   curl -fsSL https://ollama.ai/install.sh | sh
   ```

2. **Pull required models:**
   ```bash
   ollama pull llama3
   ollama pull codellama
   ```

3. **Start Ollama service:**
   ```bash
   ollama serve
   ```

## Usage

### Web Interface

1. **Register/Login:** Create an account or login to access the chatbot
2. **Start Chatting:** Use the chat interface to ask questions
3. **FAQ Access:** Browse and search through the FAQ database
4. **Admin Panel:** Manage users, FAQs, and view analytics

### API Usage

The application provides REST API endpoints for integration:

```bash
# Get chat response
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "What is PCDS?", "session_id": "123"}'

# Search FAQs
curl http://localhost:8000/api/faq/search/?q=volunteer

# Create FAQ
curl -X POST http://localhost:8000/api/faq/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"question": "How to donate?", "answer": "Visit our website..."}'
```

### Management Commands

```bash
# Load sample data
python manage.py load_sample_data

# Train AI model
python manage.py train_ai_model

# Generate reports
python manage.py generate_reports

# Backup database
python manage.py backup_database
```

## Development

### Setting up Development Environment

1. **Install development dependencies:**
   ```bash
   pip install -r requirements/development.txt
   ```

2. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

3. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   ```

4. **Run development server:**
   ```bash
   python manage.py runserver
   ```

### Running Tests

```bash
# Run all tests
python manage.py test

# Run with coverage
coverage run manage.py test
coverage report

# Run specific test file
python manage.py test tests.test_chat

# Run automated test suite
./tests/run_tests.sh
```

### Code Quality

```bash
# Format code
black .

# Sort imports
isort .

# Lint code
flake8 .

# Type checking
mypy .
```

## Deployment

### Docker Deployment

1. **Build and run with Docker Compose:**
   ```bash
   docker-compose -f docker/docker-compose.yml up -d
   ```

2. **Scale services:**
   ```bash
   docker-compose up -d --scale web=3
   ```

### Production Deployment

1. **Run deployment script:**
   ```bash
   ./deployment/deploy.sh production
   ```

2. **Setup monitoring:**
   ```bash
   # Prometheus and Grafana will be automatically configured
   # Access Grafana at http://localhost:3000
   ```

3. **Configure SSL:**
   ```bash
   certbot --nginx -d your-domain.com
   ```

### Manual Deployment

1. **Install system dependencies:**
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip nginx postgresql redis-server
   ```

2. **Setup application:**
   ```bash
   # Create virtual environment
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements/production.txt

   # Run migrations
   python manage.py migrate
   python manage.py collectstatic

   # Create superuser
   python manage.py createsuperuser
   ```

3. **Configure services:**
   ```bash
   # Copy systemd services
   sudo cp deployment/systemd/*.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable pcds-chatbot
   sudo systemctl start pcds-chatbot
   ```

## Monitoring

### Health Checks

```bash
# Run health check
./monitoring/health_check.sh

# Check specific service
curl http://localhost:8000/health/
```

### Metrics

- **Prometheus:** http://localhost:9090
- **Grafana:** http://localhost:3000 (admin/admin)
- **Application Metrics:** http://localhost:8000/metrics/

### Logging

Logs are stored in `/var/log/pcds/`:
- `django.log` - Application logs
- `gunicorn.log` - Web server logs
- `celery_worker.log` - Background task logs

## Backup and Recovery

### Automated Backup

```bash
# Run backup script
./scripts/backup.sh

# Backup with custom retention
./scripts/backup.sh --retention 60
```

### Manual Backup

```bash
# Backup database
cp db.sqlite3 backup.sqlite3

# Backup media files
tar -czf media_backup.tar.gz media/

# Backup configuration
tar -czf config_backup.tar.gz .env
```

### Recovery

```bash
# Restore database
cp backup.sqlite3 db.sqlite3

# Restore media files
tar -xzf media_backup.tar.gz

# Run migrations if needed
python manage.py migrate
```

## Troubleshooting

### Common Issues

1. **Ollama connection failed:**
   ```bash
   # Check if Ollama is running
   curl http://localhost:11434/api/tags

   # Restart Ollama
   sudo systemctl restart ollama
   ```

2. **Database connection failed:**
   ```bash
   # Check database file permissions
   ls -la db.sqlite3

   # Run database check
   python manage.py check --database default
   ```

3. **Static files not loading:**
   ```bash
   # Collect static files
   python manage.py collectstatic --clear

   # Check nginx configuration
   sudo nginx -t
   sudo systemctl restart nginx
   ```

### Debug Mode

Enable debug mode in `.env`:
```bash
DEBUG=True
```

Access Django debug toolbar at http://localhost:8000

### Logs

Check application logs:
```bash
tail -f /var/log/pcds/django.log
tail -f /var/log/pcds/gunicorn.log
```

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit changes: `git commit -am 'Add your feature'`
4. Push to branch: `git push origin feature/your-feature`
5. Create a Pull Request

### Development Guidelines

- Follow PEP 8 style guide
- Write tests for new features
- Update documentation
- Use meaningful commit messages
- Keep PRs focused on single features

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Documentation:** [docs/](docs/)
- **Issues:** [GitHub Issues](https://github.com/your-org/pcds-chatbot/issues)
- **Discussions:** [GitHub Discussions](https://github.com/your-org/pcds-chatbot/discussions)

## Acknowledgments

- Polytechnic College of Davao Del Sur (PCDS)
- Django Framework
- Ollama AI
- Bootstrap 5
- All contributors and supporters