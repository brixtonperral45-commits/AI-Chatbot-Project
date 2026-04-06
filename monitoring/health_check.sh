#!/bin/bash

# PCDS Chatbot Health Check Script
# This script performs comprehensive health checks on the application

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
APP_URL="http://localhost:8000"
HEALTH_ENDPOINT="/health/"
METRICS_ENDPOINT="/metrics/"
TIMEOUT=10
LOG_FILE="/var/log/pcds/health_check.log"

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

# Function to check HTTP endpoint
check_http_endpoint() {
    local url="$1"
    local expected_code="${2:-200}"
    local timeout="${3:-$TIMEOUT}"

    if curl -f -s --max-time "$timeout" -o /dev/null -w "%{http_code}" "$url" | grep -q "^$expected_code$"; then
        return 0
    else
        return 1
    fi
}

# Function to check application health
check_application_health() {
    print_status "Checking application health..."

    if check_http_endpoint "$APP_URL$HEALTH_ENDPOINT"; then
        print_success "Application health check passed"
        log_message "Application health check: PASSED"
        return 0
    else
        print_error "Application health check failed"
        log_message "Application health check: FAILED"
        return 1
    fi
}

# Function to check database connectivity
check_database_connectivity() {
    print_status "Checking database connectivity..."

    cd /var/www/pcds

    if sudo -u pcds bash -c "source .venv/bin/activate && python manage.py check --database default" > /dev/null 2>&1; then
        print_success "Database connectivity check passed"
        log_message "Database connectivity check: PASSED"
        return 0
    else
        print_error "Database connectivity check failed"
        log_message "Database connectivity check: FAILED"
        return 1
    fi
}

# Function to check Redis connectivity
check_redis_connectivity() {
    print_status "Checking Redis connectivity..."

    if command -v redis-cli &> /dev/null; then
        if redis-cli ping | grep -q "PONG"; then
            print_success "Redis connectivity check passed"
            log_message "Redis connectivity check: PASSED"
            return 0
        else
            print_error "Redis connectivity check failed"
            log_message "Redis connectivity check: FAILED"
            return 1
        fi
    else
        print_warning "Redis CLI not found. Skipping Redis check."
        return 0
    fi
}

# Function to check Ollama service
check_ollama_service() {
    print_status "Checking Ollama service..."

    if curl -f -s --max-time 5 http://localhost:11434/api/tags > /dev/null 2>&1; then
        print_success "Ollama service check passed"
        log_message "Ollama service check: PASSED"
        return 0
    else
        print_error "Ollama service check failed"
        log_message "Ollama service check: FAILED"
        return 1
    fi
}

# Function to check system services
check_system_services() {
    print_status "Checking system services..."

    local services=("pcds-chatbot" "pcds-celery-worker" "pcds-celery-beat" "nginx")
    local failed_services=()

    for service in "${services[@]}"; do
        if systemctl is-active --quiet "$service"; then
            print_success "Service $service is running"
        else
            print_error "Service $service is not running"
            failed_services+=("$service")
        fi
    done

    if [ ${#failed_services[@]} -eq 0 ]; then
        log_message "System services check: PASSED"
        return 0
    else
        log_message "System services check: FAILED - ${failed_services[*]}"
        return 1
    fi
}

# Function to check disk space
check_disk_space() {
    print_status "Checking disk space..."

    local disk_usage
    disk_usage=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')

    if [ "$disk_usage" -lt 90 ]; then
        print_success "Disk space check passed ($disk_usage% used)"
        log_message "Disk space check: PASSED - $disk_usage% used"
        return 0
    else
        print_error "Disk space check failed ($disk_usage% used)"
        log_message "Disk space check: FAILED - $disk_usage% used"
        return 1
    fi
}

# Function to check memory usage
check_memory_usage() {
    print_status "Checking memory usage..."

    local memory_usage
    memory_usage=$(free | grep Mem | awk '{printf "%.0f", $3/$2 * 100.0}')

    if [ "$memory_usage" -lt 90 ]; then
        print_success "Memory usage check passed ($memory_usage% used)"
        log_message "Memory usage check: PASSED - $memory_usage% used"
        return 0
    else
        print_error "Memory usage check failed ($memory_usage% used)"
        log_message "Memory usage check: FAILED - $memory_usage% used"
        return 1
    fi
}

# Function to check application metrics
check_application_metrics() {
    print_status "Checking application metrics..."

    if check_http_endpoint "$APP_URL$METRICS_ENDPOINT"; then
        print_success "Application metrics check passed"
        log_message "Application metrics check: PASSED"
        return 0
    else
        print_warning "Application metrics check failed (metrics may not be enabled)"
        log_message "Application metrics check: WARNING - metrics not available"
        return 0
    fi
}

# Function to check SSL certificate
check_ssl_certificate() {
    print_status "Checking SSL certificate..."

    if [ -f "/etc/letsencrypt/live/$(hostname)/cert.pem" ]; then
        local expiry_date
        expiry_date=$(openssl x509 -enddate -noout -in "/etc/letsencrypt/live/$(hostname)/cert.pem" | cut -d= -f2)
        local expiry_epoch
        expiry_epoch=$(date -d "$expiry_date" +%s)
        local current_epoch
        current_epoch=$(date +%s)
        local days_left=$(( (expiry_epoch - current_epoch) / 86400 ))

        if [ "$days_left" -gt 30 ]; then
            print_success "SSL certificate check passed ($days_left days left)"
            log_message "SSL certificate check: PASSED - $days_left days left"
            return 0
        else
            print_warning "SSL certificate expires soon ($days_left days left)"
            log_message "SSL certificate check: WARNING - $days_left days left"
            return 0
        fi
    else
        print_warning "SSL certificate not found. Skipping SSL check."
        return 0
    fi
}

# Function to send alert
send_alert() {
    local message="$1"
    local severity="${2:-warning}"

    print_error "ALERT: $message"

    # Here you could integrate with monitoring systems like PagerDuty, Slack, etc.
    # For example:
    # curl -X POST -H 'Content-type: application/json' \
    #   --data "{\"text\":\"PCDS Chatbot $severity: $message\"}" \
    #   YOUR_SLACK_WEBHOOK_URL

    log_message "ALERT: $message (severity: $severity)"
}

# Function to generate health report
generate_health_report() {
    print_status "Generating health report..."

    local report_file="/tmp/health_report_$(date +%Y%m%d_%H%M%S).txt"

    {
        echo "PCDS Chatbot Health Report"
        echo "Generated on: $(date)"
        echo "========================================"
        echo ""
        echo "System Information:"
        echo "- Hostname: $(hostname)"
        echo "- Uptime: $(uptime -p)"
        echo "- Load Average: $(uptime | awk -F'load average:' '{ print $2 }')"
        echo ""
        echo "Service Status:"
        systemctl status pcds-chatbot --no-pager -l | head -10
        echo ""
        systemctl status nginx --no-pager -l | head -10
        echo ""
        echo "Recent Application Logs:"
        tail -20 /var/log/pcds/django.log 2>/dev/null || echo "No application logs found"
        echo ""
        echo "Recent Health Check Logs:"
        tail -10 "$LOG_FILE" 2>/dev/null || echo "No health check logs found"

    } > "$report_file"

    print_success "Health report generated: $report_file"
    log_message "Health report generated: $report_file"
}

# Main health check function
main() {
    print_status "Starting PCDS Chatbot health checks..."

    local checks_passed=0
    local checks_failed=0
    local alerts=()

    # Run all health checks
    if check_application_health; then ((checks_passed++)); else ((checks_failed++)); alerts+=("Application health check failed"); fi
    if check_database_connectivity; then ((checks_passed++)); else ((checks_failed++)); alerts+=("Database connectivity check failed"); fi
    if check_redis_connectivity; then ((checks_passed++)); else ((checks_failed++)); fi
    if check_ollama_service; then ((checks_passed++)); else ((checks_failed++)); alerts+=("Ollama service check failed"); fi
    if check_system_services; then ((checks_passed++)); else ((checks_failed++)); alerts+=("System services check failed"); fi
    if check_disk_space; then ((checks_passed++)); else ((checks_failed++)); alerts+=("Disk space check failed"); fi
    if check_memory_usage; then ((checks_passed++)); else ((checks_failed++)); alerts+=("Memory usage check failed"); fi
    check_application_metrics
    check_ssl_certificate

    # Generate health report
    generate_health_report

    # Summary
    local total_checks=$((checks_passed + checks_failed))
    print_status "Health check summary: $checks_passed/$total_checks checks passed"

    # Send alerts for failed checks
    for alert in "${alerts[@]}"; do
        send_alert "$alert" "error"
    done

    # Exit with appropriate code
    if [ "$checks_failed" -gt 0 ]; then
        print_error "Some health checks failed. Check logs for details."
        log_message "Health check summary: $checks_passed passed, $checks_failed failed"
        exit 1
    else
        print_success "All health checks passed!"
        log_message "Health check summary: $checks_passed passed, $checks_failed failed"
        exit 0
    fi
}

# Run main function
main "$@"