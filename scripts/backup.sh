#!/bin/bash

# PCDS Chatbot Backup Script
# This script creates backups of the application data and configuration

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
BACKUP_DIR="/var/backups/pcds"
RETENTION_DAYS=30
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="pcds_backup_$TIMESTAMP"
LOG_FILE="/var/log/pcds/backup.log"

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

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

# Function to create backup directory
create_backup_directory() {
    print_status "Creating backup directory..."

    mkdir -p "$BACKUP_DIR"
    chmod 700 "$BACKUP_DIR"

    print_success "Backup directory created: $BACKUP_DIR"
}

# Function to backup database
backup_database() {
    print_status "Backing up database..."

    local db_file="/var/www/pcds/db.sqlite3"
    local backup_file="$BACKUP_DIR/${BACKUP_NAME}_database.sqlite3"

    if [ -f "$db_file" ]; then
        cp "$db_file" "$backup_file"
        chmod 600 "$backup_file"
        print_success "Database backup created: $backup_file"
        log_message "Database backup created: $backup_file"
    else
        print_warning "Database file not found: $db_file"
    fi
}

# Function to backup media files
backup_media_files() {
    print_status "Backing up media files..."

    local media_dir="/var/www/pcds/media"
    local backup_file="$BACKUP_DIR/${BACKUP_NAME}_media.tar.gz"

    if [ -d "$media_dir" ]; then
        tar -czf "$backup_file" -C /var/www/pcds media
        chmod 600 "$backup_file"
        print_success "Media files backup created: $backup_file"
        log_message "Media files backup created: $backup_file"
    else
        print_warning "Media directory not found: $media_dir"
    fi
}

# Function to backup static files
backup_static_files() {
    print_status "Backing up static files..."

    local static_dir="/var/www/pcds/staticfiles"
    local backup_file="$BACKUP_DIR/${BACKUP_NAME}_static.tar.gz"

    if [ -d "$static_dir" ]; then
        tar -czf "$backup_file" -C /var/www/pcds staticfiles
        chmod 600 "$backup_file"
        print_success "Static files backup created: $backup_file"
        log_message "Static files backup created: $backup_file"
    else
        print_warning "Static files directory not found: $static_dir"
    fi
}

# Function to backup configuration files
backup_configuration() {
    print_status "Backing up configuration files..."

    local config_files=(
        "/var/www/pcds/.env"
        "/etc/nginx/sites-available/pcds_chatbot.conf"
        "/etc/systemd/system/pcds-chatbot.service"
        "/etc/systemd/system/pcds-celery-worker.service"
        "/etc/systemd/system/pcds-celery-beat.service"
    )

    local backup_file="$BACKUP_DIR/${BACKUP_NAME}_config.tar.gz"

    # Create temporary directory for config files
    local temp_dir
    temp_dir=$(mktemp -d)

    for config_file in "${config_files[@]}"; do
        if [ -f "$config_file" ]; then
            local relative_path
            relative_path=$(basename "$config_file")
            cp "$config_file" "$temp_dir/$relative_path"
        fi
    done

    # Create archive
    tar -czf "$backup_file" -C "$temp_dir" .
    chmod 600 "$backup_file"

    # Clean up
    rm -rf "$temp_dir"

    print_success "Configuration backup created: $backup_file"
    log_message "Configuration backup created: $backup_file"
}

# Function to backup application code
backup_application_code() {
    print_status "Backing up application code..."

    local code_dir="/var/www/pcds"
    local backup_file="$BACKUP_DIR/${BACKUP_NAME}_code.tar.gz"

    # Exclude certain directories from backup
    tar -czf "$backup_file" \
        --exclude='.venv' \
        --exclude='__pycache__' \
        --exclude='*.pyc' \
        --exclude='.git' \
        --exclude='logs' \
        --exclude='staticfiles' \
        --exclude='media' \
        -C /var/www pcds

    chmod 600 "$backup_file"
    print_success "Application code backup created: $backup_file"
    log_message "Application code backup created: $backup_file"
}

# Function to create backup manifest
create_backup_manifest() {
    print_status "Creating backup manifest..."

    local manifest_file="$BACKUP_DIR/${BACKUP_NAME}_manifest.txt"

    {
        echo "PCDS Chatbot Backup Manifest"
        echo "Created on: $(date)"
        echo "Backup name: $BACKUP_NAME"
        echo "========================================"
        echo ""
        echo "Files included in this backup:"
        ls -la "$BACKUP_DIR/${BACKUP_NAME}"* 2>/dev/null || echo "No backup files found"
        echo ""
        echo "System information:"
        echo "- Hostname: $(hostname)"
        echo "- Kernel: $(uname -r)"
        echo "- Distribution: $(lsb_release -d 2>/dev/null | cut -f2 || echo 'Unknown')"
        echo ""
        echo "Application version:"
        if [ -f "/var/www/pcds/version.txt" ]; then
            cat /var/www/pcds/version.txt
        else
            echo "Version information not available"
        fi

    } > "$manifest_file"

    chmod 600 "$manifest_file"
    print_success "Backup manifest created: $manifest_file"
}

# Function to verify backup integrity
verify_backup_integrity() {
    print_status "Verifying backup integrity..."

    local backup_files
    mapfile -t backup_files < <(ls "$BACKUP_DIR/${BACKUP_NAME}"* 2>/dev/null)

    for backup_file in "${backup_files[@]}"; do
        if [ -f "$backup_file" ]; then
            if [[ "$backup_file" == *.tar.gz ]]; then
                if tar -tzf "$backup_file" > /dev/null 2>&1; then
                    print_success "Backup integrity check passed: $(basename "$backup_file")"
                else
                    print_error "Backup integrity check failed: $(basename "$backup_file")"
                    return 1
                fi
            else
                print_success "Backup file exists: $(basename "$backup_file")"
            fi
        fi
    done

    log_message "Backup integrity verification completed"
}

# Function to cleanup old backups
cleanup_old_backups() {
    print_status "Cleaning up old backups..."

    # Find and remove backups older than retention period
    find "$BACKUP_DIR" -name "pcds_backup_*" -type f -mtime +"$RETENTION_DAYS" -delete

    print_success "Old backups cleaned up (retention: $RETENTION_DAYS days)"
    log_message "Old backups cleaned up (retention: $RETENTION_DAYS days)"
}

# Function to send backup notification
send_backup_notification() {
    local status="$1"
    local message="$2"

    print_status "Sending backup notification..."

    # Log the notification
    log_message "Backup notification: $status - $message"

    # Here you could integrate with monitoring systems
    # For example, send email or Slack notification

    if [ "$status" = "success" ]; then
        print_success "Backup completed successfully"
    else
        print_error "Backup failed: $message"
    fi
}

# Function to calculate backup size
calculate_backup_size() {
    local total_size
    total_size=$(du -sh "$BACKUP_DIR/${BACKUP_NAME}"* 2>/dev/null | awk '{sum += $1} END {print sum}' || echo "0")

    print_status "Total backup size: $total_size"
    log_message "Total backup size: $total_size"
}

# Main backup function
main() {
    print_status "Starting PCDS Chatbot backup..."

    # Create backup directory
    create_backup_directory

    # Perform backups
    backup_database
    backup_media_files
    backup_static_files
    backup_configuration
    backup_application_code

    # Create manifest
    create_backup_manifest

    # Verify integrity
    if verify_backup_integrity; then
        # Calculate size
        calculate_backup_size

        # Cleanup old backups
        cleanup_old_backups

        # Send success notification
        send_backup_notification "success" "Backup completed successfully: $BACKUP_NAME"
    else
        # Send failure notification
        send_backup_notification "failure" "Backup integrity check failed"
        exit 1
    fi

    print_success "PCDS Chatbot backup completed successfully!"
    print_status "Backup location: $BACKUP_DIR"
    print_status "Backup name: $BACKUP_NAME"
}

# Function to show usage
usage() {
    echo "Usage: $0 [options]"
    echo "Options:"
    echo "  --retention DAYS    Set backup retention period in days (default: 30)"
    echo "  --help, -h          Show this help message"
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --retention)
            RETENTION_DAYS="$2"
            shift 2
            ;;
        --help|-h)
            usage
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            usage
            exit 1
            ;;
    esac
done

# Run main backup
main "$@"