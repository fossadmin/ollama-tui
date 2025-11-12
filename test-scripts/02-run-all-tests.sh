#!/usr/bin/env bash
# Automated test runner
# This script runs all our tests and reports results
# It stops at the first error so you know what to fix

# Stop on first error
set -e

echo "================================"
echo "Automated Test Suite"
echo "================================"
echo ""

# Color codes for pretty output
# These make success green, errors red, etc.
RED='\033[0;31m'      # Red color
GREEN='\033[0;32m'    # Green color
YELLOW='\033[1;33m'   # Yellow color
NC='\033[0m'          # No Color (reset)

# Functions to print colored messages
success() {
    echo -e "${GREEN}✓${NC} $1"
}

error() {
    echo -e "${RED}✗${NC} $1"
}

info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Test 1: Check if we're in nix-shell
echo "Test 1: Environment Check"
if python -c "import ollama" 2>/dev/null; then
    success "Nix shell environment loaded"
else
    error "Not in nix-shell"
    info "Fix: Run 'nix-shell' or 'direnv reload'"
    exit 1
fi
echo ""

# Test 2: Check if Ollama service is running
echo "Test 2: Ollama Service"
if systemctl is-active --quiet ollama; then
    success "Ollama service is running"
else
    error "Ollama service not running"
    info "Fix: sudo systemctl start ollama"
    exit 1
fi
echo ""

# Test 3: Check if we can reach Ollama API
echo "Test 3: Ollama API"
if curl -s http://localhost:11434/api/tags | grep -q "models"; then
    success "Ollama API is responding"
else
    error "Ollama API not responding"
    info "Check: systemctl status ollama"
    exit 1
fi
echo ""

# Test 4: Check if models are available
echo "Test 4: Model Availability"
MODEL_COUNT=$(ollama list | tail -n +2 | wc -l)
if [ "$MODEL_COUNT" -gt 0 ]; then
    success "Found $MODEL_COUNT model(s)"
    info "Available models:"
    ollama list | tail -n +2 | while read line; do
        echo "    $(echo $line | awk '{print $1}')"
    done
else
    error "No models found"
    info "Fix: ollama pull tinyllama"
    exit 1
fi
echo ""

# Test 5: Run Python tests
echo "Test 5: Python Integration"
if python test-ollama-basic.py; then
    success "Python tests passed"
else
    error "Python tests failed"
    info "Check the error messages above"
    exit 1
fi
echo ""

# Final Summary
echo "================================"
success "All tests passed!"
echo "================================"
echo ""
echo "Your test environment is working correctly."
echo "You can now:"
echo "  1. Proceed to Phase 3 (RAG system testing)"
echo "  2. Or start building your own scripts here"
echo ""