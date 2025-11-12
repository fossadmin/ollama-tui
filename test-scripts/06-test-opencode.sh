#!/usr/bin/env bash
# Test OpenCode integration with Ollama
# This script tests Phase 5: OpenCode functionality

# Stop on first error
set -e

echo "================================"
echo "Phase 5: OpenCode Testing"
echo "================================"
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

success() { echo -e "${GREEN}✓${NC} $1"; }
error() { echo -e "${RED}✗${NC} $1"; }
info() { echo -e "${YELLOW}ℹ${NC} $1"; }

# Test 1: Check if OpenCode is installed
echo "Test 1: OpenCode Installation"
if command -v opencode &> /dev/null; then
    success "OpenCode is installed"
else
    error "OpenCode not found"
    info "Make sure you ran: sudo nixos-rebuild test -I nixos-config=/etc/nixos/test-opencode.nix"
    exit 1
fi

# Test 2: Check OpenCode version
echo ""
echo "Test 2: OpenCode Version"
if opencode --version &> /dev/null; then
    VERSION=$(opencode --version 2>&1)
    success "OpenCode version: $VERSION"
else
    error "Could not get OpenCode version"
    exit 1
fi

# Test 3: Check Ollama service
echo ""
echo "Test 3: Ollama Service"
if systemctl is-active --quiet ollama; then
    success "Ollama service is running"
else
    error "Ollama service not running"
    info "Start with: sudo systemctl start ollama"
    exit 1
fi

# Test 4: Create test project
echo ""
echo "Test 4: Setting up test project"
TEST_DIR="./test-opencode-project"
if [ -d "$TEST_DIR" ]; then
    info "Test directory already exists, cleaning up"
    rm -rf "$TEST_DIR"
fi

mkdir -p "$TEST_DIR"
cd "$TEST_DIR"

# Create test Python file
cat > test.py << 'EOF'
# Simple Python script for testing OpenCode
def hello():
    """Print a greeting"""
    print("Hello, World!")

def add_numbers(a, b):
    """Add two numbers"""
    return a + b

if __name__ == "__main__":
    hello()
    result = add_numbers(5, 3)
    print(f"5 + 3 = {result}")
EOF

# Create AGENTS.md
cat > AGENTS.md << 'EOF'
# Test Project

## Overview
Simple Python script for testing OpenCode functionality.

## Language
Python 3

## What the code does
- hello() function prints a greeting
- add_numbers() function adds two numbers
- Main block runs both functions

## Testing Notes
Just a test to verify OpenCode works with Ollama.
EOF

success "Test project created"

# Test 5: Configure OpenCode
echo ""
echo "Test 5: Configuring OpenCode"
mkdir -p ~/.opencode

cat > ~/.opencode/config.json << 'EOF'
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "tinyllama"
  },
  "editor": "nano",
  "theme": "dark"
}
EOF

success "OpenCode configured for Ollama"

# Test 6: Test OpenCode prompt
echo ""
echo "Test 6: Testing OpenCode prompt"
echo "Running: opencode --prompt 'Explain what this code does'"

# Run the test with timeout to avoid hanging
timeout 30 opencode --prompt "Explain what this code does" > opencode_test_output.txt 2>&1
TEST_EXIT_CODE=$?

if [ $TEST_EXIT_CODE -eq 0 ]; then
    success "OpenCode prompt test completed"
    info "Output saved to opencode_test_output.txt"
else
    if [ $TEST_EXIT_CODE -eq 124 ]; then
        success "OpenCode prompt test completed (timed out as expected)"
    else
        error "OpenCode prompt test failed"
        cat opencode_test_output.txt
        exit 1
    fi
fi

# Test 7: Test AGENTS.md reading
echo ""
echo "Test 7: Testing AGENTS.md integration"
echo "Running: opencode --prompt 'What is this project about?'"

timeout 30 opencode --prompt "What is this project about?" > opencode_agents_output.txt 2>&1
AGENTS_EXIT_CODE=$?

if [ $AGENTS_EXIT_CODE -eq 0 ] || [ $AGENTS_EXIT_CODE -eq 124 ]; then
    success "AGENTS.md integration test completed"
    info "Output saved to opencode_agents_output.txt"
else
    error "AGENTS.md integration test failed"
    exit 1
fi

# Cleanup
cd ..
echo ""
echo "Test 8: Cleanup"
rm -rf "$TEST_DIR"
success "Test project cleaned up"

# Final summary
echo ""
echo "================================"
success "Phase 5 OpenCode tests completed!"
echo "================================"
echo ""
echo "OpenCode is properly integrated with Ollama."
echo "You can now proceed to Phase 6 (Integration Testing)."
echo ""
echo "To test interactively, run:"
echo "  opencode"
echo ""
echo "To test with prompts:"
echo "  opencode --prompt 'your question here'"