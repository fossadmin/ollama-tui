# Ollama NixOS Flake Integration

This repository can be used as a flake input to easily integrate Ollama into your NixOS configuration.

## Quick Start

### Option 1: Basic Ollama Service

Add to your `flake.nix`:

```nix
{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    ollama-nixos.url = "github:your-repo/ollama-nixos-setup";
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

### Option 2: Complete Setup with Web UI

```nix
{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    home-manager.url = "github:nix-community/home-manager";
    ollama-nixos.url = "github:your-repo/ollama-nixos-setup";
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

## Available Modules

### NixOS Modules

- `ollama-nixos.nixosModules.ollama` - Basic Ollama service
- `ollama-nixos.nixosModules.ollama-webui` - Open WebUI for Ollama
- `ollama-nixos.nixosModules.ollama-complete` - Complete setup with CLI and TUI
- `ollama-nixos.nixosModules.default` - Same as ollama-complete

### Home Manager Modules

- `ollama-nixos.homeModules.ollama-cli` - User CLI tools
- `ollama-nixos.homeModules.default` - Same as ollama-cli

## Templates

Use the built-in templates for quick setup:

```bash
# Basic setup
nix flake init -t github:your-repo/ollama-nixos-setup#basic

# Complete setup
nix flake init -t github:your-repo/ollama-nixos-setup#complete
```

## Development

Enter the development environment:

```bash
nix develop github:your-repo/ollama-nixos-setup
```

## Configuration Options

### Ollama Service

```nix
services.ollama = {
  enable = true;
  acceleration = "cuda"; # null, "cuda", "rocm", or "cpu"
  listenAddress = "127.0.0.1:11434";
  models = [ "llama3.2" "codellama" ];
  openFirewall = false;
};
```

### Complete Setup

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

### Home Manager

```nix
programs.ollama-cli = {
  enable = true;
  enableTUI = true;
  enableScripts = true;
  configDir = "~/.ollama-cli";
};
```

## Testing

Run the test suite:

```bash
cd test-scripts
python 01-test-ollama-basic.py
./02-run-all-tests.sh
```