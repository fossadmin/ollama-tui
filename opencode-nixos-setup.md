# OpenCode.ai Setup on NixOS with Ollama

Complete guide to install and configure OpenCode.ai to use your local Ollama instance.

## Part 1: NixOS Installation

### Option 1: System-Wide Installation (Recommended)

OpenCode is available in nixpkgs unstable! Add to your `/etc/nixos/configuration.nix`:

```nix
{ config, pkgs, ... }:

{
  # Ensure Ollama is running
  services.ollama = {
    enable = true;
    acceleration = "cuda"; # or "rocm" for AMD, or null for CPU
    listenAddress = "127.0.0.1:11434";
  };

  # Install OpenCode from nixpkgs unstable
  environment.systemPackages = with pkgs; [
    opencode
  ];

  # Optional: Open WebUI if you still want the web interface
  services.open-webui = {
    enable = true;
    port = 8080;
    environment = {
      OLLAMA_BASE_URL = "http://127.0.0.1:11434";
    };
  };
}
```

Apply the configuration:
```bash
sudo nixos-rebuild switch
```

### Option 2: Using nixpkgs-unstable Channel

If you're on NixOS stable but want opencode from unstable:

```nix
{ config, pkgs, ... }:

let
  # Import unstable channel
  unstable = import <nixpkgs-unstable> { config = config.nixpkgs.config; };
in
{
  services.ollama.enable = true;
  
  environment.systemPackages = with pkgs; [
    unstable.opencode  # Get opencode from unstable
  ];
}
```

Then add the unstable channel:
```bash
sudo nix-channel --add https://nixos.org/channels/nixpkgs-unstable nixpkgs-unstable
sudo nix-channel --update
sudo nixos-rebuild switch
```

### Option 3: Using Nix Flakes (Most Flexible)

Create or edit your `flake.nix`:

```nix
{
  description = "NixOS configuration with OpenCode";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }: {
    nixosConfigurations.yourhostname = nixpkgs.lib.nixosSystem {
      system = "x86_64-linux";
      modules = [
        ./configuration.nix
        {
          environment.systemPackages = with nixpkgs.legacyPackages.x86_64-linux; [
            opencode
          ];
        }
      ];
    };
  };
}
```

### Option 4: User Installation with nix-env

Install for current user only:

```bash
# From unstable channel
nix-env -iA nixpkgs-unstable.opencode

# Or with flakes
nix profile install nixpkgs#opencode
```

## Part 2: Configure OpenCode for Ollama

### 2.1 Initial Setup

First run to create config:
```bash
opencode
```

This will create `~/.opencode/config.json`

### 2.2 Configure Ollama Provider

Edit `~/.opencode/config.json`:

```json
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "llama3.2"
  },
  "editor": "vim",
  "theme": "dark"
}
```

### 2.3 Available Ollama Models Configuration

You can specify different models for different tasks:

```json
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "llama3.2",
    "chat_model": "llama3.2",
    "code_model": "codellama",
    "embedding_model": "nomic-embed-text"
  },
  "editor": "vim",
  "theme": "dark",
  "auto_approve": false
}
```

### 2.4 Pull Required Models

```bash
# Pull models you want to use
ollama pull llama3.2
ollama pull codellama
ollama pull mistral
ollama pull nomic-embed-text

# Verify models are available
ollama list
```

## Part 3: Using OpenCode with Ollama

### 3.1 Basic Usage

```bash
# Start OpenCode in your project directory
cd ~/projects/myapp
opencode

# OpenCode will create AGENTS.md in your project
# This file helps it understand your project structure
```

### 3.2 AGENTS.md File

OpenCode automatically creates `AGENTS.md` in your project root. Edit it to provide context:

```markdown
# Project Context

## Overview
This is a web application built with React and FastAPI.

## Tech Stack
- Frontend: React 18 + TypeScript + Vite
- Backend: FastAPI + SQLAlchemy
- Database: PostgreSQL

## Project Structure
- `/src` - React frontend code
- `/backend` - Python FastAPI code
- `/tests` - Test files

## Coding Standards
- Use TypeScript for all frontend code
- Follow PEP 8 for Python
- Write tests for new features

## Important Notes
- API endpoints are prefixed with /api/v1/
- Authentication uses JWT tokens
- Environment variables in .env.example
```

### 3.3 Interactive Commands

Within OpenCode:

```bash
# Chat mode
> What's the architecture of this app?

# Edit files
> Edit src/components/Header.tsx to add a dark mode toggle

# Create new files
> Create a new API endpoint for user profiles

# Plan mode (review before applying)
> /plan Add error handling to all API endpoints

# Build mode (apply changes)
> /build Refactor the auth module

# Switch models
> /model codellama

# Show context
> /context

# Exit
> /exit
```

### 3.4 Command Line Options

```bash
# Start with specific model
opencode --model codellama

# Start with a prompt
opencode --prompt "Add tests for the user service"

# Use different provider temporarily
opencode --provider openai

# Specify config file
opencode --config ~/myproject/opencode-config.json
```

## Part 4: Advanced Ollama Configuration

### 4.1 Model Performance Tuning

Edit `~/.opencode/config.json` to tune model parameters:

```json
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "llama3.2",
    "options": {
      "temperature": 0.7,
      "top_p": 0.9,
      "top_k": 40,
      "num_ctx": 4096,
      "num_predict": 2048
    }
  }
}
```

### 4.2 Multiple Model Profiles

Create different config files for different use cases:

**~/.opencode/config-fast.json** (Fast responses):
```json
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "llama3.2:7b-q4_0"
  }
}
```

**~/.opencode/config-quality.json** (Better quality):
```json
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "llama3.2:70b"
  }
}
```

Use them:
```bash
opencode --config ~/.opencode/config-fast.json
opencode --config ~/.opencode/config-quality.json
```

### 4.3 Remote Ollama Instance

If you have Ollama running on another machine:

```json
{
  "provider": "ollama",
  "ollama": {
    "url": "http://192.168.1.100:11434",
    "model": "llama3.2"
  }
}
```

Make sure to allow remote access in your NixOS config:
```nix
services.ollama.listenAddress = "0.0.0.0:11434";
networking.firewall.allowedTCPPorts = [ 11434 ];
```

## Part 5: Workflow Integration

### 5.1 Git Integration

OpenCode can help with git workflows:

```bash
# Generate commit message
git add .
opencode --prompt "Generate a commit message for staged changes"

# Code review
git diff main | opencode --prompt "Review these changes"
```

### 5.2 VSCode Integration

Add to `.vscode/tasks.json`:

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "OpenCode",
      "type": "shell",
      "command": "opencode",
      "problemMatcher": [],
      "presentation": {
        "reveal": "always",
        "panel": "new"
      }
    },
    {
      "label": "OpenCode with prompt",
      "type": "shell",
      "command": "opencode --prompt '${input:prompt}'",
      "problemMatcher": []
    }
  ],
  "inputs": [
    {
      "id": "prompt",
      "type": "promptString",
      "description": "What do you want OpenCode to do?"
    }
  ]
}
```

### 5.3 Shell Aliases

Add to `~/.bashrc` or `~/.zshrc`:

```bash
# Quick OpenCode aliases
alias oc='opencode'
alias ocf='opencode --config ~/.opencode/config-fast.json'
alias ocq='opencode --config ~/.opencode/config-quality.json'
alias occ='opencode --model codellama'

# OpenCode with specific prompts
alias oc-review='opencode --prompt "Review the code in this project"'
alias oc-tests='opencode --prompt "Add tests for recent changes"'
alias oc-docs='opencode --prompt "Update documentation"'
```

### 5.4 CI/CD Integration

Use OpenCode in GitHub Actions:

```yaml
name: AI Code Review

on: [pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Ollama
        run: |
          curl -fsSL https://ollama.ai/install.sh | sh
          ollama pull llama3.2
      
      - name: Install OpenCode
        run: go install github.com/sst/opencode@latest
      
      - name: Review PR
        run: |
          git diff origin/main | opencode --prompt "Review these changes"
```

## Part 6: Comparing with Your Custom CLI

### Use OpenCode For:
- ✅ Interactive coding sessions with TUI
- ✅ File editing and code generation
- ✅ Plan/Build workflow for reviewing changes
- ✅ GitHub Actions integration
- ✅ Multi-provider flexibility

### Use Your Custom CLI For:
- ✅ RAG queries over large document sets
- ✅ Per-directory OLLAMA.md memory
- ✅ Background document indexing
- ✅ Batch processing multiple queries
- ✅ Custom automation scripts
- ✅ Deep ChromaDB integration

### Use Both Together:

```bash
# Use custom CLI for RAG queries
cd ~/projects/myapp
ollama-code --rag-dir . -m "What does the auth system do?"

# Then use OpenCode for coding
opencode --prompt "Add 2FA to the auth system based on the current implementation"
```

## Part 7: Troubleshooting

### OpenCode Can't Connect to Ollama

```bash
# Check Ollama is running
systemctl status ollama

# Test connection
curl http://localhost:11434/api/tags

# Restart Ollama
sudo systemctl restart ollama
```

### Model Not Found

```bash
# List available models
ollama list

# Pull the model
ollama pull llama3.2

# Verify in OpenCode config
cat ~/.opencode/config.json
```

### Performance Issues

```bash
# Use smaller/quantized models
ollama pull llama3.2:7b-q4_0

# Update config to use it
{
  "ollama": {
    "model": "llama3.2:7b-q4_0"
  }
}
```

### AGENTS.md Not Being Read

```bash
# Make sure AGENTS.md is in project root
ls AGENTS.md

# Add explicit context
opencode --prompt "Read the AGENTS.md file first, then: [your request]"
```

## Part 8: Quick Reference

### Essential Commands

```bash
# Start OpenCode
opencode

# With specific model
opencode --model codellama

# With prompt
opencode --prompt "Add error handling"

# Plan mode
> /plan [request]

# Build mode
> /build [request]

# Switch models
> /model mistral

# Exit
> /exit
```

### Model Recommendations

| Task | Recommended Model |
|------|------------------|
| General coding | `llama3.2` |
| Code-specific | `codellama` |
| Fast responses | `llama3.2:7b-q4_0` |
| Best quality | `llama3.2:70b` |
| Embeddings | `nomic-embed-text` |

### Config Locations

- Main config: `~/.opencode/config.json`
- Project context: `./AGENTS.md` (in project root)
- Sessions: `~/.opencode/sessions/`

## Part 9: Next Steps

1. **Start with a test project** to get familiar with OpenCode
2. **Create a good AGENTS.md** file for your main project
3. **Experiment with different models** to find what works best
4. **Set up shell aliases** for common tasks
5. **Integrate with your existing tools** (git, VSCode, etc.)

## Resources

- OpenCode GitHub: https://github.com/sst/opencode
- Ollama Models: https://ollama.ai/library
- Your Custom CLI: Still valuable for RAG and batch operations!

---

You now have the best of both worlds: OpenCode for interactive coding with a great TUI, and your custom CLI for RAG and advanced document queries!