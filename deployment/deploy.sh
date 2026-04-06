#!/bin/bash

# PCDS Chatbot Deployment Script
# This script handles deployment to different environments

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="pcds-chatbot"
DEPLOY_ENV=${1:-staging}
BACKUP_DIR="/var/backups/pcds"
LOG_DIR="/var/log/pcds"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check deployment prerequisites
check_prerequisites() {
    print_status "Checking deployment prerequisites..."

    # Check if running as root
    if [[ $EUID -ne 0 ]]; then
        print_error "This script must be run as root"
        exit 1
    fi

    # Check required commands
    local required_commands=("git" "python3" "pip3" "nginx" "systemctl" "certbot")
    for cmd in "${required_commands[@]}"; do
        if ! command -v "$cmd" &> /dev/null; then
            print_error "Required command not found: $cmd"
            exit 1
        fi
    done

    print_success "Prerequisites check passed"
}

# Function to create backup
create_backup() {
    print_status "Creating backup..."

    # Create backup directory if it doesn't exist
    mkdir -p "$BACKUP_DIR"

    # Backup database
    if [ -f "/var/www/pcds/db.sqlite3" ]; then
        cp "/var/www/pcds/db.sqlite3" "$BACKUP_DIR/db_$(date +%Y%m%d_%H%M%S).sqlite3"
    fi

    # Backup media files
    if [ -d "/var/www/pcds/media" ]; then
        tar -czf "$BACKUP_DIR/media_$(date +%Y%m%d_%H%M%S).tar.gz" -C /var/www/pcds media
    fi

    print_success "Backup created in $BACKUP_DIR"
}

# Function to setup deployment directories
setup_directories() {
    print_status "Setting up deployment directories..."

    # Create application directory
    mkdir -p /var/www/pcds

    # Create log directory
    mkdir -p "$LOG_DIR"

    # Create run directory for sockets
    mkdir -p /run/celery
    mkdir -p /run/gunicorn

    # Set proper permissions
    chown -R pcds:pcds /var/www/pcds
    chown -R pcds:pcds "$LOG_DIR"
    chown -R pcds:pcds /run/celery
    chown -R pcds:pcds /run/gunicorn

    print_success "Deployment directories setup completed"
}

# Function to deploy application code
deploy_code() {
    print_status "Deploying application code..."

    # Change to application directory
    cd /var/www/pcds

    # Clone or update repository
    if [ ! -d ".git" ]; then
        git clone https://github.com/your-org/pcds-chatbot.git .
    else
        git fetch origin
        git reset --hard origin/main
    fi

    # Set proper permissions
    chown -R pcds:pcds .

    print_success "Application code deployed"
}

# Function to setup Python environment
setup_python_environment() {
    print_status "Setting up Python environment..."

    cd /var/www/pcds

    # Create virtual environment
    sudo -u pcds python3 -m venv .venv

    # Activate virtual environment and install dependencies
    sudo -u pcds bash -c "source .venv/bin/activate && pip install --upgrade pip"
    sudo -u pcds bash -c "source .venv/bin/activate && pip install -r requirements/production.txt"

    print_success "Python environment setup completed"
}

# Function to run database migrations
run_migrations() {
    print_status "Running database migrations..."

    cd /var/www/pcds

    # Run migrations
    sudo -u pcds bash -c "source .venv/bin/activate && python manage.py migrate"

    print_success "Database migrations completed"
}

# Function to collect static files
collect_static_files() {
    print_status "Collecting static files..."

    cd /var/www/pcds

    # Collect static files
    sudo -u pcds bash -c "source .venv/bin/activate && python manage.py collectstatic --noinput"

    print_success "Static files collected"
}

# Function to setup services
setup_services() {
    print_status "Setting up system services..."

    # Copy systemd service files
    cp deployment/systemd/*.service /etc/systemd/system/

    # Reload systemd
    systemctl daemon-reload

    # Enable services
    systemctl enable pcds-chatbot
    systemctl enable pcds-celery-worker
    systemctl enable pcds-celery-beat

    print_success "System services setup completed"
}

# Function to configure nginx
configure_nginx() {
    print_status "Configuring Nginx..."

    # Copy nginx configuration
    cp nginx/pcds_chatbot.conf /etc/nginx/sites-available/

    # Enable site
    ln -sf /etc/nginx/sites-available/pcds_chatbot.conf /etc/nginx/sites-enabled/

    # Remove default site
    rm -f /etc/nginx/sites-enabled/default

    # Test configuration
    nginx -t

    print_success "Nginx configured"
}

# Function to setup SSL certificate
setup_ssl_certificate() {
    print_status "Setting up SSL certificate..."

    # Get domain name from environment or configuration
    DOMAIN_NAME=$(grep DOMAIN_NAME .env | cut -d '=' -f2 | tr -d '"')

    if [ -n "$DOMAIN_NAME" ]; then
        # Obtain SSL certificate
        certbot --nginx -d "$DOMAIN_NAME" --non-interactive --agree-tos --email admin@pcds.edu.ph
        print_success "SSL certificate obtained for $DOMAIN_NAME"
    else
        print_warning "DOMAIN_NAME not set. Skipping SSL setup."
    fi
}

# Function to restart services
restart_services() {
    print_status "Restarting services..."

    # Restart application services
    systemctl restart pcds-chatbot
    systemctl restart pcds-celery-worker
    systemctl restart pcds-celery-beat

    # Restart web server
    systemctl restart nginx

    # Wait for services to start
    sleep 10

    # Check service status
    if systemctl is-active --quiet pcds-chatbot; then
        print_success "PCDS Chatbot service is running"
    else
        print_error "PCDS Chatbot service failed to start"
        exit 1
    fi

    print_success "Services restarted successfully"
}

# Function to run health checks
run_health_checks() {
    print_status "Running health checks..."

    # Check if application is responding
    if curl -f -s http://localhost/health/ > /dev/null; then
        print_success "Application health check passed"
    else
        print_error "Application health check failed"
        exit 1
    fi

    # Check database connectivity
    cd /var/www/pcds
    if sudo -u pcds bash -c "source .venv/bin/activate && python manage.py check --database default" > /dev/null; then
        print_success "Database connectivity check passed"
    else
        print_error "Database connectivity check failed"
        exit 1
    fi
}

# Function to cleanup old backups
cleanup_old_backups() {
    print_status "Cleaning up old backups..."

    # Keep only last 7 days of backups
    find "$BACKUP_DIR" -name "*.sqlite3" -mtime +7 -delete
    find "$BACKUP_DIR" -name "*.tar.gz" -mtime +7 -delete

    print_success "Old backups cleaned up"
}

# Function to send deployment notification
send_notification() {
    print_status "Sending deployment notification..."

    # This could be integrated with Slack, email, or other notification systems
    # For now, just log the deployment
    echo "Deployment completed successfully on $(date)" >> "$LOG_DIR/deployment.log"

    print_success "Deployment notification sent"
}

# Function to rollback deployment
rollback_deployment() {
    print_status "Rolling back deployment..."

    # Stop services
    systemctl stop pcds-chatbot pcds-celery-worker pcds-celery-beat

    # Restore from backup
    if [ -f "$BACKUP_DIR/db_$(date +%Y%m%d)*.sqlite3" ]; then
        cp "$BACKUP_DIR/db_$(date +%Y%m%d)*.sqlite3" /var/www/pcds/db.sqlite3
        chown pcds:pcds /var/www/pcds/db.sqlite3
    fi

    # Restart services
    systemctl start pcds-chatbot pcds-celery-worker pcds-celery-beat

    print_success "Deployment rolled back"
}

# Main deployment function
main() {
    print_status "Starting deployment to $DEPLOY_ENV environment..."

    # Check prerequisites
    check_prerequisites

    # Create backup
    create_backup

    # Setup directories
    setup_directories

    # Deploy code
    deploy_code

    # Setup Python environment
    setup_python_environment

    # Run migrations
    run_migrations

    # Collect static files
    collect_static_files

    # Setup services
    setup_services

    # Configure nginx
    configure_nginx

    # Setup SSL (only for production)
    if [ "$DEPLOY_ENV" = "production" ]; then
        setup_ssl_certificate
    fi

    # Restart services
    restart_services

    # Run health checks
    run_health_checks

    # Cleanup
    cleanup_old_backups

    # Send notification
    send_notification

    print_success "Deployment to $DEPLOY_ENV completed successfully!"
    print_status "Application is now running at http://localhost"
}

# Function to show usage
usage() {
    echo "Usage: $0 [environment]"
    echo "Environments: staging, production"
    echo "Default: staging"
}

# Parse command line arguments
case "$1" in
    staging|production)
        DEPLOY_ENV="$1"
        ;;
    --rollback)
        rollback_deployment
        exit 0
        ;;
    --help|-h)
        usage
        exit 0
        ;;
    *)
        usage
        exit 1
        ;;
esac

# Run main deployment
main "$@"