#!/usr/bin/env bash
# Production deployment script
# USE WITH CAUTION - This makes permanent changes

set -e

echo "================================"
echo "Production Deployment"
echo "================================"
echo ""
echo "⚠️  WARNING: This will make permanent changes to your system"
echo ""
read -p "Have you run ALL tests successfully? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Deployment cancelled. Run tests first!"
    exit 1
fi

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

success() { echo -e "${GREEN}✓${NC} $1"; }
info() { echo -e "${YELLOW}ℹ${NC} $1"; }

echo ""
echo "Step 1: Create backup of current generation"
CURRENT_GEN=$(nixos-rebuild list-generations | grep current | awk '{print $1}')
echo "Current generation: $CURRENT_GEN" > ~/rollback-generation.txt
success "Saved rollback info to ~/rollback-generation.txt"

echo ""
echo "Step 2: Copy test environment to production location"
if [ ! -d ~/ollama-cli ]; then
    mkdir -p ~/ollama-cli
    cp -r ~/test-ollama-cli/* ~/ollama-cli/
    success "Copied to ~/ollama-cli"
else
    info "~/ollama-cli already exists"
    read -p "Overwrite with test version? (yes/no): " overwrite
    if [ "$overwrite" = "yes" ]; then
        cp -r ~/test-ollama-cli/* ~/ollama-cli/
        success "Updated ~/ollama-cli"
    fi
fi

echo ""
echo "Step 3: Create wrapper scripts"
cd ~/ollama-cli

# ollama-code wrapper
cat > ollama-code << 'EOF'
#!/usr/bin/env bash
cd ~/ollama-cli
exec python ollama-cli.py "$@"
EOF

# ollama-tui wrapper
cat > ollama-tui << 'EOF'
#!/usr/bin/env bash
cd ~/ollama-cli
exec python ollama-tui.py "$@"
EOF

# ollama-index wrapper
cat > ollama-index << 'EOF'
#!/usr/bin/env bash
cd ~/ollama-cli
exec python rag-indexer.py "$@"
EOF

chmod +x ollama-code ollama-tui ollama-index
success "Created wrapper scripts"

echo ""
echo "Step 4: Install wrapper scripts system-wide"
sudo ln -sf ~/ollama-cli/ollama-code /usr/local/bin/ollama-code
sudo ln -sf ~/ollama-cli/ollama-tui /usr/local/bin/ollama-tui
sudo ln -sf ~/ollama-cli/ollama-index /usr/local/bin/ollama-index
success "Installed to /usr/local/bin"

echo ""
echo "Step 5: Set up direnv for production"
cd ~/ollama-cli
echo "use nix" > .envrc
direnv allow
success "direnv configured"

echo ""
echo "Step 6: Apply NixOS configuration"
info "Checking if Ollama module exists..."
if [ -f /etc/nixos/modules/ollama.nix ]; then
    success "Ollama module already exists"
else
    info "Creating Ollama module..."
    sudo mkdir -p /etc/nixos/modules
    sudo cp /etc/nixos/test-ollama.nix /etc/nixos/modules/ollama.nix
    success "Created Ollama module"

    info "You need to add this to /etc/nixos/configuration.nix imports:"
    echo "    ./modules/ollama.nix"
    echo ""
    read -p "Press Enter when you've added it to configuration.nix..."
fi

echo ""
info "Building NixOS configuration..."
sudo nixos-rebuild build

echo ""
read -p "Build successful. Apply changes? (yes/no): " apply
if [ "$apply" = "yes" ]; then
    sudo nixos-rebuild switch
    success "NixOS configuration applied"
else
    info "Skipped applying. Run manually: sudo nixos-rebuild switch"
fi

echo ""
echo "================================"
success "Deployment Complete!"
echo "================================"
echo ""
echo "You can now use:"
echo "  • ollama-code    - CLI interface"
echo "  • ollama-tui     - TUI interface"
echo "  • ollama-index   - Background indexer"
echo "  • opencode       - Coding assistant"
echo ""
echo "To rollback if needed:"
echo "  sudo nixos-rebuild switch --switch-generation $CURRENT_GEN"
echo ""