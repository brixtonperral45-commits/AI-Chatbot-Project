# PCDS Chatbot Makefile
# Common development and deployment tasks

.PHONY: help install setup run test clean deploy backup restore

# Default target
help:
	@echo "PCDS Chatbot - Available commands:"
	@echo ""
	@echo "Development:"
	@echo "  make install     - Install development dependencies"
	@echo "  make setup       - Setup development environment"
	@echo "  make run         - Run development server"
	@echo "  make test        - Run test suite"
	@echo "  make lint        - Run code quality checks"
	@echo "  make format      - Format code with black and isort"
	@echo ""
	@echo "Deployment:"
	@echo "  make deploy      - Deploy to production"
	@echo "  make backup      - Create backup"
	@echo "  make restore     - Restore from backup"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean       - Clean temporary files"
	@echo "  make health      - Run health checks"
	@echo "  make logs        - Show application logs"

# Install development dependencies
install:
	pip install -r requirements/development.txt

# Setup development environment
setup: install
	python manage.py migrate
	python manage.py createsuperuser --noinput || true
	python manage.py load_sample_data

# Run development server
run:
	python manage.py runserver

# Run test suite
test:
	python manage.py test

# Run comprehensive test suite
test-all:
	./tests/run_tests.sh

# Run code quality checks
lint:
	black --check .
	isort --check-only .
	flake8 .
	mypy .

# Format code
format:
	black .
	isort .

# Clean temporary files
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .coverage htmlcov/ test_results/ coverage_reports/

# Deploy to production
deploy:
	./deployment/deploy.sh production

# Create backup
backup:
	./scripts/backup.sh

# Restore from backup (requires BACKUP_FILE variable)
restore:
	@if [ -z "$(BACKUP_FILE)" ]; then \
		echo "Usage: make restore BACKUP_FILE=path/to/backup"; \
		exit 1; \
	fi
	./scripts/restore.sh $(BACKUP_FILE)

# Run health checks
health:
	./monitoring/health_check.sh

# Show application logs
logs:
	tail -f logs/django.log

# Build Docker images
docker-build:
	docker-compose -f docker/docker-compose.yml build

# Run with Docker
docker-run:
	docker-compose -f docker/docker-compose.yml up

# Run with Docker (detached)
docker-run-d:
	docker-compose -f docker/docker-compose.yml up -d

# Stop Docker containers
docker-stop:
	docker-compose -f docker/docker-compose.yml down

# Run automated setup
auto-setup:
	chmod +x scripts/setup.sh
	./scripts/setup.sh

# Update dependencies
update-deps:
	pip install --upgrade -r requirements/base.txt
	pip install --upgrade -r requirements/development.txt
	pip install --upgrade -r requirements/production.txt

# Generate documentation
docs:
	sphinx-build docs/ docs/_build/

# Run security checks
security:
	bandit -r .
	safety check

# Database operations
db-migrate:
	python manage.py makemigrations
	python manage.py migrate

db-reset:
	python manage.py reset_db
	python manage.py migrate

# Load sample data
load-data:
	python manage.py load_sample_data

# Collect static files
collect-static:
	python manage.py collectstatic --noinput

# Create superuser
create-superuser:
	python manage.py createsuperuser

# Run Celery worker
celery-worker:
	celery -A chatbot worker --loglevel=info

# Run Celery beat
celery-beat:
	celery -A chatbot beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler

# Check Django configuration
check:
	python manage.py check --deploy

# Generate requirements files
requirements:
	pip freeze > requirements.txt

# Update pip
update-pip:
	pip install --upgrade pip