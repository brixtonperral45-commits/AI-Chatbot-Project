#!/bin/bash

# PCDS Chatbot Setup Script
# This script automates the installation and configuration of the PCDS chatbot application

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="chatbot"
PYTHON_VERSION="3.10"
OLLAMA_VERSION="0.1.29"
NODE_VERSION="18"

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

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check system requirements
check_system_requirements() {
    print_status "Checking system requirements..."

    # Check OS
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="linux"
        PACKAGE_MANAGER="apt"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
        PACKAGE_MANAGER="brew"
    else
        print_error "Unsupported operating system: $OSTYPE"
        exit 1
    fi

    print_success "Detected OS: $OS"

    # Check if required commands exist
    local required_commands=("python3" "pip3" "git" "curl" "wget")
    for cmd in "${required_commands[@]}"; do
        if ! command_exists "$cmd"; then
            print_error "Required command not found: $cmd"
            print_error "Please install $cmd and try again"
            exit 1
        fi
    done

    print_success "All required commands are available"
}

# Function to install system dependencies
install_system_dependencies() {
    print_status "Installing system dependencies..."

    if [[ "$OS" == "linux" ]]; then
        # Update package list
        sudo apt update

        # Install Python and pip
        sudo apt install -y python3 python3-pip python3-venv python3-dev

        # Install build tools
        sudo apt install -y build-essential

        # Install SQLite
        sudo apt install -y sqlite3 libsqlite3-dev

        # Install Node.js and npm
        curl -fsSL https://deb.nodesource.com/setup_$NODE_VERSION.x | sudo -E bash -
        sudo apt install -y nodejs

        # Install nginx
        sudo apt install -y nginx

        # Install certbot for SSL
        sudo apt install -y certbot python3-certbot-nginx

    elif [[ "$OS" == "macos" ]]; then
        # Check if Homebrew is installed
        if ! command_exists "brew"; then
            print_error "Homebrew is not installed. Please install Homebrew first:"
            print_error "https://brew.sh/"
            exit 1
        fi

        # Install Python
        brew install python@$PYTHON_VERSION

        # Install Node.js
        brew install node@$NODE_VERSION

        # Install nginx
        brew install nginx

        # Install SQLite
        brew install sqlite
    fi

    print_success "System dependencies installed"
}

# Function to setup Python virtual environment
setup_python_environment() {
    print_status "Setting up Python virtual environment..."

    # Create virtual environment
    python3 -m venv .venv

    # Activate virtual environment
    source .venv/bin/activate

    # Upgrade pip
    pip install --upgrade pip

    print_success "Python virtual environment created"
}

# Function to install Python dependencies
install_python_dependencies() {
    print_status "Installing Python dependencies..."

    # Activate virtual environment
    source .venv/bin/activate

    # Install requirements
    pip install -r requirements/base.txt
    pip install -r requirements/production.txt

    print_success "Python dependencies installed"
}

# Function to install Ollama
install_ollama() {
    print_status "Installing Ollama..."

    if [[ "$OS" == "linux" ]]; then
        # Download and install Ollama
        curl -fsSL https://ollama.ai/install.sh | sh

        # Start Ollama service
        sudo systemctl enable ollama
        sudo systemctl start ollama

    elif [[ "$OS" == "macos" ]]; then
        # Install Ollama using Homebrew
        brew install ollama

        # Start Ollama service
        brew services start ollama
    fi

    # Wait for Ollama to start
    sleep 5

    # Pull required models
    ollama pull llama2
    ollama pull codellama

    print_success "Ollama installed and configured"
}

# Function to setup database
setup_database() {
    print_status "Setting up database..."

    # Activate virtual environment
    source .venv/bin/activate

    # Run Django migrations
    python manage.py migrate

    # Load sample data
    python manage.py load_sample_data

    print_success "Database setup completed"
}

# Function to setup static files
setup_static_files() {
    print_status "Setting up static files..."

    # Activate virtual environment
    source .venv/bin/activate

    # Collect static files
    python manage.py collectstatic --noinput

    print_success "Static files collected"
}

# Function to setup nginx
setup_nginx() {
    print_status "Setting up Nginx..."

    # Copy nginx configuration
    sudo cp deployment/nginx/pcds_chatbot.conf /etc/nginx/sites-available/
    sudo ln -sf /etc/nginx/sites-available/pcds_chatbot.conf /etc/nginx/sites-enabled/

    # Remove default nginx site
    sudo rm -f /etc/nginx/sites-enabled/default

    # Test nginx configuration
    sudo nginx -t

    # Restart nginx
    sudo systemctl restart nginx
    sudo systemctl enable nginx

    print_success "Nginx configured"
}

# Function to setup systemd service
setup_systemd_service() {
    print_status "Setting up systemd service..."

    # Copy systemd service file
    sudo cp deployment/systemd/pcds-chatbot.service /etc/systemd/system/

    # Reload systemd
    sudo systemctl daemon-reload

    # Enable and start service
    sudo systemctl enable pcds-chatbot
    sudo systemctl start pcds-chatbot

    print_success "Systemd service configured"
}

# Function to setup SSL certificate
setup_ssl() {
    print_status "Setting up SSL certificate..."

    # Get domain name from environment or ask user
    if [[ -z "$DOMAIN_NAME" ]]; then
        read -p "Enter your domain name: " DOMAIN_NAME
    fi

    # Obtain SSL certificate
    sudo certbot --nginx -d $DOMAIN_NAME

    print_success "SSL certificate obtained"
}

# Function to setup monitoring
setup_monitoring() {
    print_status "Setting up monitoring..."

    # Install Prometheus
    if [[ "$OS" == "linux" ]]; then
        # Download and install Prometheus
        wget https://github.com/prometheus/prometheus/releases/download/v2.40.0/prometheus-2.40.0.linux-amd64.tar.gz
        tar xvfz prometheus-2.40.0.linux-amd64.tar.gz
        sudo mv prometheus-2.40.0.linux-amd64 /opt/prometheus

        # Create Prometheus user
        sudo useradd --no-create-home --shell /bin/false prometheus

        # Create systemd service for Prometheus
        sudo cp monitoring/prometheus/prometheus.service /etc/systemd/system/
        sudo systemctl daemon-reload
        sudo systemctl start prometheus
        sudo systemctl enable prometheus

    elif [[ "$OS" == "macos" ]]; then
        brew install prometheus
        brew services start prometheus
    fi

    # Install Grafana
    if [[ "$OS" == "linux" ]]; then
        # Add Grafana repository
        wget -q -O - https://packages.grafana.com/gpg.key | sudo apt-key add -
        echo "deb https://packages.grafana.com/oss/deb stable main" | sudo tee /etc/apt/sources.list.d/grafana.list

        # Install Grafana
        sudo apt update
        sudo apt install -y grafana

        # Start Grafana
        sudo systemctl start grafana-server
        sudo systemctl enable grafana-server

    elif [[ "$OS" == "macos" ]]; then
        brew install grafana
        brew services start grafana
    fi

    print_success "Monitoring setup completed"
}

# Function to create admin user
create_admin_user() {
    print_status "Creating admin user..."

    # Activate virtual environment
    source .venv/bin/activate

    # Create superuser
    python manage.py createsuperuser --noinput --username admin --email admin@pcds.edu.ph

    print_success "Admin user created"
}

# Function to run tests
run_tests() {
    print_status "Running tests..."

    # Activate virtual environment
    source .venv/bin/activate

    # Run Django tests
    python manage.py test

    print_success "Tests completed"
}

# Function to display completion message
display_completion_message() {
    print_success "PCDS Chatbot setup completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Access the application at: http://localhost:8000"
    echo "2. Admin panel: http://localhost:8000/admin"
    echo "3. Grafana dashboard: http://localhost:3000"
    echo "4. Prometheus metrics: http://localhost:9090"
    echo ""
    echo "Default admin credentials:"
    echo "Username: admin"
    echo "Password: (set during setup)"
    echo ""
    print_warning "Remember to change the default admin password!"
}

# Main setup function
main() {
    print_status "Starting PCDS Chatbot setup..."

    # Check if running as root (not recommended for development)
    if [[ $EUID -eq 0 ]]; then
        print_warning "Running as root. This is not recommended for development environments."
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi

    # Run setup steps
    check_system_requirements
    install_system_dependencies
    setup_python_environment
    install_python_dependencies
    install_ollama
    setup_database
    setup_static_files
    setup_nginx
    setup_systemd_service
    setup_ssl
    setup_monitoring
    create_admin_user
    run_tests

    display_completion_message
}

# Run main function
main "$@"