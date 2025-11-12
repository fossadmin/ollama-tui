{
  description = "Ollama TUI - Modern terminal interface with CLI, RAG, and NixOS integration";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
    home-manager = {
      url = "github:nix-community/home-manager";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs = { self, nixpkgs, flake-utils, home-manager }:
    let
      # System types that this flake supports
      supportedSystems = [ "x86_64-linux" "aarch64-linux" ];

      # Helper function to generate outputs for each system
      forAllSystems = nixpkgs.lib.genAttrs supportedSystems;

      # Import nixpkgs with overlays
      pkgsFor = system: import nixpkgs {
        inherit system;
        overlays = [ self.overlays.default ];
      };
    in
    {
      # NixOS Modules
      nixosModules = {
        # Main Ollama service module
        ollama = import ./nixosModules/ollama.nix;

        # Ollama with Open WebUI
        ollama-webui = import ./nixosModules/ollama-webui.nix;

        # Complete Ollama setup (service + tools)
        ollama-complete = import ./nixosModules/ollama-complete.nix;

        # Default module (includes everything)
        default = self.nixosModules.ollama-complete;
      };

      # Home Manager Modules
      homeModules = {
        # Ollama CLI tools for user environment
        ollama-cli = import ./homeModules/ollama-cli.nix;

        # Default home module
        default = self.homeModules.ollama-cli;
      };

      # Package overlays
      overlays = {
        # Ollama CLI tools overlay
        ollama-tools = import ./overlays/ollama-tools.nix;

        # Default overlay
        default = self.overlays.ollama-tools;
      };

      # Packages (for each system)
      packages = forAllSystems (system: {
        # Ollama TUI application
        ollama-tui = (pkgsFor system).callPackage ./packages/ollama-tui.nix {};

        # Ollama CLI tools
        ollama-cli = (pkgsFor system).callPackage ./packages/ollama-cli.nix {};

        # Default package
        default = self.packages.${system}.ollama-tui;
      });

      # Development shell
      devShells = forAllSystems (system: {
        default = (pkgsFor system).callPackage ./shell.nix {};
      });

      # Templates for quick setup
      templates = {
        # Basic Ollama setup
        basic = {
          path = ./templates/basic;
          description = "Basic Ollama NixOS configuration";
        };

        # Complete setup with RAG and TUI
        complete = {
          path = ./templates/complete;
          description = "Complete Ollama setup with CLI, RAG, and TUI";
        };

        # Default template
        default = self.templates.basic;
      };

      # For flake-utils compatibility
      inherit (flake-utils.lib.eachSystem supportedSystems) formatter;


    };
}