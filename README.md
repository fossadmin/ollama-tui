# Ollama TUI - Modern Terminal Interface for Ollama

[![NixOS](https://img.shields.io/badge/NixOS-5277C3?style=for-the-badge&logo=nixos&logoColor=white)](https://nixos.org/)
[![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)](https://ollama.ai/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)

## A modern terminal interface for Ollama with advanced features including Retrieval-Augmented Generation (RAG), conversation management, and cross-platform support.

### 📜 Disclaimer

_**This entire project was initially "vibe coded" with the help of Claude AI and
subsequently modified using opencode.ai with Grok Code Fast 1 and Gemini Flash
latest. While AI assistance was instrumental in development, all code has been
reviewed and tested for functionality.**_

## 🚀 Features

### Core Components

- **Ollama Service**: Local AI model execution with GPU acceleration support
- **Enhanced CLI**: Python-based command-line interface with RAG capabilities
- **Text User Interface (TUI)**: Modern terminal interface with syntax
  highlighting
- **Open WebUI**: Web-based interface for Ollama models
- **Background RAG Indexer**: Automatic document indexing service

### Advanced Features

- **Retrieval-Augmented Generation (RAG)**: Search through your documents for
  context-aware responses
- **Persistent Memory**: Project-specific memory files (OLLAMA.md) for context
- **Conversation Management**: Save, load, and manage chat sessions
- **Multi-format Document Support**: PDF, DOCX, Markdown, code files, and more
- **Model Comparison**: Compare responses from multiple models
- **Background Indexing**: Watch directories and auto-index new documents

### Integration

- **direnv Support**: Automatic environment activation
- **Nix Flakes**: Reproducible builds and deployments
- **Systemd Services**: Background indexing and Open WebUI
- **VSCode Integration**: Tasks and shortcuts for development

## 🚀 Future Plans

### Cross-Platform Support

The project aims to expand beyond NixOS to support multiple Linux distributions
and operating systems:

- **Arch Linux**: AUR package and installation scripts
- **Ubuntu/Debian**: DEB packages and APT repository
- **Fedora/RHEL**: RPM packages and COPR repository
- **macOS**: Homebrew formula and native builds
- **Windows**: WSL integration and native Windows builds

### Enhanced Features

- **Plugin System**: Extensible architecture for custom tools and integrations
- **Multi-Model Support**: Simultaneous management of multiple Ollama instances
- **Advanced RAG**: Integration with additional vector databases and embedding
  models
- **Collaboration Features**: Shared conversations and model fine-tuning
  workflows

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Usage](#usage)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Contributing](#contributing)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## 📋 Prerequisites

- **NixOS 23.11 or later**
- **Git** for cloning repositories
- **direnv** for environment management
- **curl** for API testing
- **Optional**: NVIDIA GPU with CUDA drivers for GPU acceleration

### System Requirements

- **RAM**: Minimum 4GB, recommended 8GB+ for larger models
- **Storage**: 10GB+ free space for models and document storage
- **Network**: Internet connection for downloading models

## 🚀 Quick Start

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd ollama-tui
   ```

2. **Enable direnv:**
   ```bash
   direnv allow
   ```

3. **Run the complete setup:**
   ```bash
   # Follow the complete setup guide
   bat guides/complete-ollama-setup.md
   ```

4. **Test the installation:**
   ```bash
   cd test-scripts
   python 01-test-ollama-basic.py
   ```

5. **Start using Ollama:**
   ```bash
   # CLI mode
   ollama-code "Hello, how are you?"

   # TUI mode
   ollama-tui

   # Web UI (if configured)
   # Visit http://localhost:8080
   ```

## 📦 Installation

This project provides multiple installation paths depending on your needs:

### Option 1: Complete Setup (Recommended)

Follow the comprehensive guide for full system integration:

- [Complete Ollama Setup Guide](guides/complete-ollama-setup.md)

### Option 2: Basic NixOS Setup

For minimal Ollama service setup:

- [NixOS Setup Guide](guides/ollama-nixos-setup.md)

### Option 3: OpenCode Integration

For integration with OpenCode projects:

- [OpenCode NixOS Setup](guides/opencode-nixos-setup.md)

### Option 4: Manual Installation

For custom installations or development:

1. Install NixOS dependencies
2. Configure Ollama service
3. Set up Python environment
4. Configure RAG system

See the [testing guide](guides/testing-guide.md) for detailed verification
steps.

### Option 5: Flake Integration (New)

This repository can be used as a flake input to easily integrate Ollama into
your NixOS configuration.

#### Quick Flake Setup

**Basic Ollama Service:**

```nix
{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    ollama-nixos.url = "github:your-repo/ollama-tui";
  };

  outputs = { nixpkgs, ollama-nixos, ... }: {
    nixosConfigurations.your-host = nixpkgs.lib.nixosSystem {
      system = "x86_64-linux";
      modules = [
        ollama-nixos.nixosModules.ollama
        {
          services.ollama = {
            enable = true;
            acceleration = "cpu"; # or "cuda" for NVIDIA
            models = [ "tinyllama" ];
          };
        }
      ];
    };
  };
}
```

**Complete Setup with Web UI:**

```nix
{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    home-manager.url = "github:nix-community/home-manager";
    ollama-nixos.url = "github:your-repo/ollama-tui";
  };

  outputs = { nixpkgs, home-manager, ollama-nixos, ... }: {
    nixosConfigurations.your-host = nixpkgs.lib.nixosSystem {
      system = "x86_64-linux";
      modules = [
        ollama-nixos.nixosModules.default
        home-manager.nixosModules.home-manager
        {
          services.ollama-complete = {
            enable = true;
            acceleration = "cuda";
            models = [ "llama3.2" "codellama" ];
            enableWebUI = true;
            openFirewall = true;
          };

          home-manager.users.your-user = {
            imports = [ ollama-nixos.homeModules.default ];
            programs.ollama-cli.enable = true;
          };
        }
      ];
    };
  };
}
```

#### Available Flake Modules

**NixOS Modules:**

- `ollama-nixos.nixosModules.ollama` - Basic Ollama service
- `ollama-nixos.nixosModules.ollama-webui` - Open WebUI for Ollama
- `ollama-nixos.nixosModules.ollama-complete` - Complete setup with CLI and TUI
- `ollama-nixos.nixosModules.default` - Same as ollama-complete

**Home Manager Modules:**

- `ollama-nixos.homeModules.ollama-cli` - User CLI tools
- `ollama-nixos.homeModules.default` - Same as ollama-cli

#### Flake Templates

Use built-in templates for quick setup:

```bash
# Basic setup
nix flake init -t github:your-repo/ollama-tui#basic

# Complete setup
nix flake init -t github:your-repo/ollama-tui#complete
```

#### Flake Configuration Options

**Ollama Service:**

```nix
services.ollama = {
  enable = true;
  acceleration = "cuda"; # null, "cuda", "rocm", or "cpu"
  listenAddress = "127.0.0.1:11434";
  models = [ "llama3.2" "codellama" ];
  openFirewall = false;
};
```

**Complete Setup:**

```nix
services.ollama-complete = {
  enable = true;
  acceleration = "cuda";
  models = [ "llama3.2" ];
  enableWebUI = true;
  webUIPort = 8080;
  enableCLI = true;
  enableTUI = true;
  openFirewall = true;
};
```

**Home Manager:**

```nix
programs.ollama-cli = {
  enable = true;
  enableTUI = true;
  enableScripts = true;
  configDir = "~/.ollama-cli";
};
```

## 💻 Usage

### Command Line Interface

The enhanced CLI provides powerful features for interacting with Ollama models:

```bash
# Interactive mode with RAG
ollama-code

# Single query with memory context
ollama-code -m "Explain the authentication flow"

# With specific model
ollama-code --model codellama -m "Review this code"

# Index documents for RAG
ollama-code --rag-dir ~/projects --index-only
```

### Text User Interface

The TUI provides a modern terminal interface:

```bash
# Start the TUI
ollama-tui

# Features:
# - Syntax-highlighted code display
# - File upload and viewing
# - Tabbed interface
# - Conversation history
# - Image display support
```

### Web Interface

Access Open WebUI at `http://localhost:8080` for:

- Chat interface
- Model management
- Document upload
- RAG configuration

### Memory System

Each directory can have its own `OLLAMA.md` file for persistent context:

```bash
# Create project memory
echo "# Project Context
Tech stack: React, FastAPI, PostgreSQL
Architecture: Microservices" > OLLAMA.md

# The CLI will automatically use this context
ollama-code
```

### Conversation Management

```bash
# Inside the CLI or TUI
/save my-conversation    # Save current chat
/load my-conversation    # Load saved chat
/list                   # List all conversations
/delete old-chat        # Remove conversation
```

## 🧪 Testing

Comprehensive testing suite to verify all components:

### Automated Testing

```bash
cd test-scripts

# Run all tests
./02-run-all-tests.sh

# Individual test components
python 01-test-ollama-basic.py    # Basic Ollama tests
python 03-test-rag.py             # RAG system tests
python 04-test-tui-minimal.py     # Minimal TUI tests
python 05-test-tui-interactive.py # Interactive TUI tests
```

### Manual Testing

Follow the [complete testing guide](guides/testing-guide.md) for:

- Phase-by-phase component testing
- System backup and rollback procedures
- Troubleshooting common issues

### Test Coverage

- ✅ Ollama service functionality
- ✅ Python environment setup
- ✅ RAG document indexing and retrieval
- ✅ TUI interface rendering
- ✅ Conversation persistence
- ✅ Memory system
- ✅ Background indexing

## 📁 Project Structure

```
.
├── flake.nix                  # Flake configuration for modular setup
├── nixosModules/              # NixOS service modules
│   ├── ollama.nix            # Basic Ollama service
│   ├── ollama-webui.nix      # Open WebUI integration
│   └── ollama-complete.nix   # Complete setup module
├── homeModules/               # Home Manager modules
│   └── ollama-cli.nix        # User CLI tools
├── overlays/                  # Package overlays
│   └── ollama-tools.nix      # Custom Ollama tools
├── packages/                  # Custom packages
│   ├── ollama-tui.nix        # TUI package
│   └── ollama-cli.nix        # CLI package
├── templates/                 # Flake templates
│   ├── basic/                # Basic setup template
│   └── complete/             # Complete setup template
├── guides/                    # Setup and usage guides
│   ├── complete-ollama-setup.md
│   ├── ollama-nixos-setup.md
│   ├── opencode-nixos-setup.md
│   └── testing-guide.md
├── test-scripts/              # Automated testing suite
│   ├── 01-test-ollama-basic.py
│   ├── 02-run-all-tests.sh
│   └── ...
├── AGENTS.md                  # Agent development guidelines
├── ollama-tui.py             # Text User Interface
├── shell.nix                 # Development environment
├── .envrc                    # direnv configuration
└── README.md                 # This file
```

## ⚙️ Configuration

### Ollama Configuration

```nix
# /etc/nixos/configuration.nix
services.ollama = {
  enable = true;
  acceleration = "cuda";  # or "rocm" for AMD, null for CPU
  listenAddress = "127.0.0.1:11434";
};
```

### CLI Configuration

```json
// ~/.ollama-cli/config.json
{
  "default_model": "llama3.2",
  "rag_enabled": true,
  "rag_directories": ["~/Documents", "~/projects"],
  "temperature": 0.7,
  "max_tokens": 2048,
  "context_window": 4096
}
```

### Environment Variables

```bash
# Ollama
OLLAMA_HOST=http://127.0.0.1:11434

# Open WebUI
WEBUI_AUTH=True
OLLAMA_BASE_URL=http://127.0.0.1:11434
```

## 🤝 Contributing

We welcome contributions! Please follow our guidelines:

### Development Setup

1. Fork the repository
2. Follow the [agent guidelines](AGENTS.md)
3. Use the provided Nix environment
4. Run tests before submitting PRs

### Code Style

- Python: Follow PEP 8 with Ruff linting
- Nix: Use `statix` for linting
- JavaScript/TypeScript: ESLint with Prettier
- Commit messages: Conventional commits format

### Testing

- All changes must pass existing tests
- Add tests for new features
- Follow the testing guide procedures

## 🔧 Troubleshooting

### Common Issues

**Ollama service not starting:**

```bash
sudo systemctl status ollama
sudo systemctl start ollama
journalctl -u ollama -n 50
```

**RAG indexing fails:**

```bash
# Check ChromaDB storage
ls -la ~/.ollama-cli/rag/

# Rebuild index
ollama-code --rag-dir ~/docs --index-only
```

**TUI display issues:**

```bash
# Check terminal capabilities
echo $TERM

# Ensure modern terminal (kitty, alacritty, gnome-terminal)
# Minimum size: 80x24 characters
```

**Memory not loading:**

```bash
# Check OLLAMA.md exists
ls -la OLLAMA.md

# Validate JSON syntax
python -m json.tool ~/.ollama-cli/config.json
```

See the
[troubleshooting section](guides/complete-ollama-setup.md#part-10-troubleshooting)
for detailed solutions.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file
for details.

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai/) for the AI model runtime
- [NixOS](https://nixos.org/) for the declarative Linux distribution
- [Open WebUI](https://github.com/open-webui/open-webui) for the web interface
- [ChromaDB](https://www.trychroma.com/) for vector database functionality
- [Textual](https://textual.textualize.io/) for the TUI framework

## 📚 Additional Resources

- [Ollama Documentation](https://ollama.ai/docs)
- [NixOS Manual](https://nixos.org/manual/nixos/stable/)
- [Open WebUI Documentation](https://docs.openwebui.com/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [LangChain Documentation](https://python.langchain.com/)

---

**Happy coding with Ollama! 🤖✨**
