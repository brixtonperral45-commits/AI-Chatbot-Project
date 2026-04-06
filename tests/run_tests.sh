#!/bin/bash

# PCDS Chatbot Test Runner
# This script runs all tests and generates reports

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="chatbot"
TEST_RESULTS_DIR="test_results"
COVERAGE_DIR="coverage_reports"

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

# Function to setup test environment
setup_test_environment() {
    print_status "Setting up test environment..."

    # Create test results directory
    mkdir -p "$TEST_RESULTS_DIR"
    mkdir -p "$COVERAGE_DIR"

    # Activate virtual environment if it exists
    if [ -f ".venv/bin/activate" ]; then
        source .venv/bin/activate
    fi

    # Install test dependencies
    pip install -r requirements/development.txt

    print_success "Test environment setup completed"
}

# Function to run unit tests
run_unit_tests() {
    print_status "Running unit tests..."

    python -m pytest tests/unit/ \
        --verbose \
        --tb=short \
        --junitxml="$TEST_RESULTS_DIR/unit_tests.xml" \
        --html="$TEST_RESULTS_DIR/unit_tests.html" \
        --self-contained-html

    print_success "Unit tests completed"
}

# Function to run integration tests
run_integration_tests() {
    print_status "Running integration tests..."

    python -m pytest tests/integration/ \
        --verbose \
        --tb=short \
        --junitxml="$TEST_RESULTS_DIR/integration_tests.xml" \
        --html="$TEST_RESULTS_DIR/integration_tests.html" \
        --self-contained-html

    print_success "Integration tests completed"
}

# Function to run API tests
run_api_tests() {
    print_status "Running API tests..."

    python -m pytest tests/api/ \
        --verbose \
        --tb=short \
        --junitxml="$TEST_RESULTS_DIR/api_tests.xml" \
        --html="$TEST_RESULTS_DIR/api_tests.html" \
        --self-contained-html

    print_success "API tests completed"
}

# Function to run end-to-end tests
run_e2e_tests() {
    print_status "Running end-to-end tests..."

    # Check if Selenium is available
    if command -v google-chrome &> /dev/null || command -v chromium-browser &> /dev/null; then
        python -m pytest tests/e2e/ \
            --verbose \
            --tb=short \
            --junitxml="$TEST_RESULTS_DIR/e2e_tests.xml" \
            --html="$TEST_RESULTS_DIR/e2e_tests.html" \
            --self-contained-html
        print_success "End-to-end tests completed"
    else
        print_warning "Browser not found. Skipping end-to-end tests."
    fi
}

# Function to run performance tests
run_performance_tests() {
    print_status "Running performance tests..."

    # Run locust for load testing
    if command -v locust &> /dev/null; then
        locust --headless \
            --users 10 \
            --spawn-rate 1 \
            --run-time 30s \
            --html "$TEST_RESULTS_DIR/performance_report.html" \
            --csv "$TEST_RESULTS_DIR/performance_stats"
        print_success "Performance tests completed"
    else
        print_warning "Locust not found. Skipping performance tests."
    fi
}

# Function to run coverage analysis
run_coverage_analysis() {
    print_status "Running coverage analysis..."

    python -m pytest \
        --cov=. \
        --cov-report=html:"$COVERAGE_DIR/htmlcov" \
        --cov-report=xml:"$COVERAGE_DIR/coverage.xml" \
        --cov-report=term-missing \
        --cov-fail-under=80

    print_success "Coverage analysis completed"
}

# Function to run security tests
run_security_tests() {
    print_status "Running security tests..."

    # Run bandit for security linting
    if command -v bandit &> /dev/null; then
        bandit -r . -f json -o "$TEST_RESULTS_DIR/security_report.json"
        bandit -r . -f txt -o "$TEST_RESULTS_DIR/security_report.txt"
        print_success "Security tests completed"
    else
        print_warning "Bandit not found. Skipping security tests."
    fi
}

# Function to run accessibility tests
run_accessibility_tests() {
    print_status "Running accessibility tests..."

    # Run axe-core or similar accessibility testing
    if command -v pa11y &> /dev/null; then
        pa11y http://localhost:8000 --reporter json > "$TEST_RESULTS_DIR/accessibility_report.json"
        pa11y http://localhost:8000 --reporter html > "$TEST_RESULTS_DIR/accessibility_report.html"
        print_success "Accessibility tests completed"
    else
        print_warning "Pa11y not found. Skipping accessibility tests."
    fi
}

# Function to generate test summary
generate_test_summary() {
    print_status "Generating test summary..."

    # Create summary report
    {
        echo "# PCDS Chatbot Test Summary"
        echo "Generated on: $(date)"
        echo ""
        echo "## Test Results"
        echo ""

        # Count test results
        if [ -f "$TEST_RESULTS_DIR/unit_tests.xml" ]; then
            UNIT_TESTS=$(grep -c "<testcase" "$TEST_RESULTS_DIR/unit_tests.xml" 2>/dev/null || echo "0")
            UNIT_FAILURES=$(grep -c "<failure>" "$TEST_RESULTS_DIR/unit_tests.xml" 2>/dev/null || echo "0")
            echo "- Unit Tests: $UNIT_TESTS tests, $UNIT_FAILURES failures"
        fi

        if [ -f "$TEST_RESULTS_DIR/integration_tests.xml" ]; then
            INTEGRATION_TESTS=$(grep -c "<testcase" "$TEST_RESULTS_DIR/integration_tests.xml" 2>/dev/null || echo "0")
            INTEGRATION_FAILURES=$(grep -c "<failure>" "$TEST_RESULTS_DIR/integration_tests.xml" 2>/dev/null || echo "0")
            echo "- Integration Tests: $INTEGRATION_TESTS tests, $INTEGRATION_FAILURES failures"
        fi

        if [ -f "$TEST_RESULTS_DIR/api_tests.xml" ]; then
            API_TESTS=$(grep -c "<testcase" "$TEST_RESULTS_DIR/api_tests.xml" 2>/dev/null || echo "0")
            API_FAILURES=$(grep -c "<failure>" "$TEST_RESULTS_DIR/api_tests.xml" 2>/dev/null || echo "0")
            echo "- API Tests: $API_TESTS tests, $API_FAILURES failures"
        fi

        # Coverage information
        if [ -f "$COVERAGE_DIR/coverage.xml" ]; then
            COVERAGE=$(grep -o 'line-rate="[0-9.]*"' "$COVERAGE_DIR/coverage.xml" | head -1 | sed 's/line-rate="//' | sed 's/"//' | awk '{print $1 * 100}')
            echo "- Code Coverage: ${COVERAGE}%"
        fi

        echo ""
        echo "## Reports Location"
        echo "All test reports are available in the '$TEST_RESULTS_DIR' directory."
        echo "Coverage reports are available in the '$COVERAGE_DIR' directory."

    } > "$TEST_RESULTS_DIR/test_summary.md"

    print_success "Test summary generated: $TEST_RESULTS_DIR/test_summary.md"
}

# Function to cleanup test environment
cleanup_test_environment() {
    print_status "Cleaning up test environment..."

    # Remove temporary files
    find . -name "*.pyc" -delete
    find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true

    print_success "Test environment cleaned up"
}

# Main test function
main() {
    print_status "Starting PCDS Chatbot test suite..."

    # Setup
    setup_test_environment

    # Run tests
    run_unit_tests
    run_integration_tests
    run_api_tests
    run_e2e_tests
    run_performance_tests
    run_coverage_analysis
    run_security_tests
    run_accessibility_tests

    # Generate reports
    generate_test_summary

    # Cleanup
    cleanup_test_environment

    print_success "All tests completed successfully!"
    print_status "Check the '$TEST_RESULTS_DIR' directory for detailed reports."
}

# Run main function
main "$@"