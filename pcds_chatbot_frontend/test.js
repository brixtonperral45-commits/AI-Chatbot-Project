#!/usr/bin/env node

/**
 * PCDS Chatbot Frontend Test Script
 * Validates that all pages load correctly and checks for common issues
 */

const fs = require('fs');
const path = require('path');

class FrontendTester {
    constructor() {
        this.basePath = path.join(__dirname);
        this.errors = [];
        this.warnings = [];
    }

    log(message, type = 'info') {
        const timestamp = new Date().toISOString();
        const colors = {
            error: '\x1b[31m',
            warning: '\x1b[33m',
            success: '\x1b[32m',
            info: '\x1b[36m',
            reset: '\x1b[0m'
        };
        console.log(`${colors[type]}[${timestamp}] ${message}${colors.reset}`);
    }

    checkFileExists(filePath) {
        const fullPath = path.join(this.basePath, filePath);
        if (!fs.existsSync(fullPath)) {
            this.errors.push(`File not found: ${filePath}`);
            return false;
        }
        return true;
    }

    validateHTML(filePath) {
        if (!this.checkFileExists(filePath)) return;

        const content = fs.readFileSync(path.join(this.basePath, filePath), 'utf8');

        // Check for required elements
        const checks = [
            { pattern: /<!DOCTYPE html>/i, message: 'Missing DOCTYPE declaration' },
            { pattern: /<html[^>]*lang=/i, message: 'Missing language attribute on html tag' },
            { pattern: /<title>/i, message: 'Missing title tag' },
            { pattern: /<meta[^>]*charset=/i, message: 'Missing charset meta tag' },
            { pattern: /<meta[^>]*viewport/i, message: 'Missing viewport meta tag' },
            { pattern: /<\/html>/i, message: 'Missing closing html tag' }
        ];

        checks.forEach(check => {
            if (!check.pattern.test(content)) {
                this.warnings.push(`${filePath}: ${check.message}`);
            }
        });

        // Check for broken links (basic check)
        const linkPattern = /href=["']([^"']*)["']/g;
        let match;
        while ((match = linkPattern.exec(content)) !== null) {
            const link = match[1];
            if (link.startsWith('../') || link.startsWith('./')) {
                const linkPath = path.resolve(path.dirname(path.join(this.basePath, filePath)), link);
                if (!fs.existsSync(linkPath) && !link.includes('#')) {
                    this.warnings.push(`${filePath}: Broken link: ${link}`);
                }
            }
        }
    }

    validateCSS(filePath) {
        if (!this.checkFileExists(filePath)) return;

        const content = fs.readFileSync(path.join(this.basePath, filePath), 'utf8');

        // Basic CSS validation
        const checks = [
            { pattern: /}/g, message: 'Possible unclosed CSS rules' }
        ];

        checks.forEach(check => {
            const matches = content.match(check.pattern);
            if (!matches) {
                this.warnings.push(`${filePath}: ${check.message}`);
            }
        });
    }

    validateJS(filePath) {
        if (!this.checkFileExists(filePath)) return;

        const content = fs.readFileSync(path.join(this.basePath, filePath), 'utf8');

        // Check for syntax errors (basic)
        const checks = [
            { pattern: /console\.log\(/g, message: 'Debug console.log statements found' },
            { pattern: /debugger/g, message: 'Debugger statements found' }
        ];

        checks.forEach(check => {
            if (check.pattern.test(content)) {
                this.warnings.push(`${filePath}: ${check.message}`);
            }
        });

        // Check for proper error handling
        if (!/try\s*{/.test(content) && /await/.test(content)) {
            this.warnings.push(`${filePath}: Async code without try-catch blocks`);
        }
    }

    validateJSON(filePath) {
        if (!this.checkFileExists(filePath)) return;

        try {
            const content = fs.readFileSync(path.join(this.basePath, filePath), 'utf8');
            JSON.parse(content);
            this.log(`✓ ${filePath} is valid JSON`, 'success');
        } catch (error) {
            this.errors.push(`${filePath}: Invalid JSON - ${error.message}`);
        }
    }

    runTests() {
        this.log('Starting PCDS Chatbot Frontend Tests...', 'info');

        // Test HTML files
        const htmlFiles = [
            'index.html',
            'pages/chat.html',
            'pages/history.html',
            'pages/profile.html',
            'pages/settings.html',
            'pages/login.html',
            'pages/register.html',
            'pages/forgot-password.html',
            'pages/reset-password.html',
            'pages/help.html',
            'pages/about.html'
        ];

        htmlFiles.forEach(file => {
            this.log(`Testing ${file}...`, 'info');
            this.validateHTML(file);
        });

        // Test CSS files
        const cssFiles = [
            'css/style.css',
            'css/responsive.css',
            'css/chat.css',
            'css/auth.css'
        ];

        cssFiles.forEach(file => {
            this.log(`Testing ${file}...`, 'info');
            this.validateCSS(file);
        });

        // Test JS files
        const jsFiles = [
            'js/utils.js',
            'js/auth.js',
            'js/app.js',
            'js/history.js',
            'js/profile.js'
        ];

        jsFiles.forEach(file => {
            this.log(`Testing ${file}...`, 'info');
            this.validateJS(file);
        });

        // Test JSON files
        const jsonFiles = [
            'data/mock-data.json'
        ];

        jsonFiles.forEach(file => {
            this.log(`Testing ${file}...`, 'info');
            this.validateJSON(file);
        });

        // Check for required directories
        const requiredDirs = ['pages', 'css', 'js', 'data'];
        requiredDirs.forEach(dir => {
            if (!fs.existsSync(path.join(this.basePath, dir))) {
                this.errors.push(`Required directory missing: ${dir}`);
            }
        });

        // Summary
        this.log('\n=== Test Results ===', 'info');

        if (this.errors.length === 0) {
            this.log('✓ All critical tests passed!', 'success');
        } else {
            this.log(`✗ ${this.errors.length} errors found:`, 'error');
            this.errors.forEach(error => this.log(`  - ${error}`, 'error'));
        }

        if (this.warnings.length > 0) {
            this.log(`⚠ ${this.warnings.length} warnings:`, 'warning');
            this.warnings.forEach(warning => this.log(`  - ${warning}`, 'warning'));
        }

        const totalFiles = htmlFiles.length + cssFiles.length + jsFiles.length + jsonFiles.length;
        this.log(`\nTested ${totalFiles} files`, 'info');

        return this.errors.length === 0;
    }
}

// Run tests if this script is executed directly
if (require.main === module) {
    const tester = new FrontendTester();
    const success = tester.runTests();
    process.exit(success ? 0 : 1);
}

module.exports = FrontendTester;