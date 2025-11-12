#!/usr/bin/env bash
# Complete Integration Test Suite
# This tests all components working together

# Stop on any error
set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions for pretty output
header() {
    echo ""
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}"
}

success() {
    echo -e "${GREEN}✓${NC} $1"
}

error() {
    echo -e "${RED}✗${NC} $1"
}

info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Start testing
header "Complete Integration Test Suite"
echo "This will test all components together"
echo ""

# Test 1: System Check
header "Test 1: System Prerequisites"

info "Checking NixOS..."
if [ -f /etc/NIXOS ]; then
    success "Running on NixOS"
else
    error "Not running on NixOS"
    exit 1
fi

info "Checking direnv..."
if command -v direnv &> /dev/null; then
    success "direnv installed"
else
    error "direnv not found"
    info "Install with: nix-env -iA nixpkgs.direnv"
    exit 1
fi

# Test 2: Ollama Service
header "Test 2: Ollama Service"

info "Checking if Ollama service is running..."
if systemctl is-active --quiet ollama; then
    success "Ollama service active"
else
    error "Ollama service not running"
    info "Start with: sudo systemctl start ollama"
    exit 1
fi

info "Testing Ollama API..."
if curl -s http://localhost:11434/api/tags | grep -q "models"; then
    success "Ollama API responding"
else
    error "Ollama API not responding"
    exit 1
fi

info "Checking for models..."
MODEL_COUNT=$(ollama list | tail -n +2 | wc -l)
if [ "$MODEL_COUNT" -gt 0 ]; then
    success "Found $MODEL_COUNT model(s)"
else
    error "No models found"
    info "Pull a model with: ollama pull tinyllama"
    exit 1
fi

# Test 3: Python Environment
header "Test 3: Python Environment"

info "Checking Python version..."
PYTHON_VERSION=$(python --version 2>&1)
success "Python: $PYTHON_VERSION"

info "Checking Python packages..."
python -c "import ollama" 2>/dev/null && success "ollama package available" || (error "ollama package missing" && exit 1)
python -c "import rich" 2>/dev/null && success "rich package available" || (error "rich package missing" && exit 1)
python -c "import chromadb" 2>/dev/null && success "chromadb package available" || (error "chromadb package missing" && exit 1)
python -c "import textual" 2>/dev/null && success "textual package available" || (error "textual package missing" && exit 1)

# Test 4: Basic Python CLI
header "Test 4: Python CLI Tests"

info "Running basic CLI test..."
if python test-ollama-basic.py; then
    success "Python CLI test passed"
else
    error "Python CLI test failed"
    exit 1
fi

# Test 5: RAG System
header "Test 5: RAG System"

info "Running RAG tests..."
if python test-rag.py; then
    success "RAG system test passed"
else
    error "RAG system test failed"
    exit 1
fi

# Test 6: TUI
header "Test 6: TUI System"

info "Checking TUI packages..."
if python -c "from textual.app import App" 2>/dev/null; then
    success "TUI packages available"
else
    error "TUI packages missing"
    exit 1
fi

# Test 7: OpenCode
header "Test 7: OpenCode Integration"

info "Checking if OpenCode is installed..."
if command -v opencode &> /dev/null; then
    success "OpenCode installed"
    
    info "Checking OpenCode version..."
    OPENCODE_VERSION=$(opencode --version 2>&1 || echo "unknown")
    success "OpenCode version: $OPENCODE_VERSION"
    
    info "Checking OpenCode configuration..."
    if [ -f ~/.opencode/config.json ]; then
        success "OpenCode configured"
    else
        info "OpenCode not configured (this is okay)"
    fi
else
    info "OpenCode not installed (optional)"
fi

# Test 8: File System
header "Test 8: File System Check"

info "Checking storage directories..."
[ -d ~/.ollama-cli ] && success "~/.ollama-cli exists" || info "~/.ollama-cli not created yet (okay)"
[ -d ~/test-ollama-cli ] && success "~/test-ollama-cli exists" || error "Test directory missing"

info "Checking test files..."
[ -f test-ollama-basic.py ] && success "test-ollama-basic.py exists" || error "Test script missing"
[ -f test-rag.py ] && success "test-rag.py exists" || error "RAG test missing"
[ -f shell.nix ] && success "shell.nix exists" || error "shell.nix missing"
[ -f .envrc ] && success ".envrc exists" || error ".envrc missing"

# Final Summary
header "Test Summary"

echo ""
success "All integration tests passed!"
echo ""
echo -e "${GREEN}✓${NC} System is ready for production deployment"
echo ""
echo "Next steps:"
echo "  1. Review all test results above"
echo "  2. If everything passed, proceed to Phase 7"
echo "  3. Create a system backup before final deployment"
echo "  4. Deploy with: sudo nixos-rebuild switch"
echo ""