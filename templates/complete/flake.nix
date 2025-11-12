{
  description = "Complete Ollama setup with CLI, RAG, and TUI";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    home-manager = {
      url = "github:nix-community/home-manager";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    ollama-nixos.url = "github:your-repo/ollama-nixos-setup";
  };

  outputs = { nixpkgs, home-manager, ollama-nixos, ... }: {
    nixosConfigurations.your-hostname = nixpkgs.lib.nixosSystem {
      system = "x86_64-linux";
      modules = [
        # Import the complete Ollama setup
        ollama-nixos.nixosModules.default

        # Home Manager
        home-manager.nixosModules.home-manager

        # Your system configuration
        ({ config, ... }: {
          services.ollama-complete = {
            enable = true;
            acceleration = "cpu"; # Change to "cuda" for NVIDIA, "rocm" for AMD
            models = [ "llama3.2" "codellama" ];
            enableWebUI = true;
            webUIPort = 8080;
            openFirewall = true;
          };

          home-manager = {
            useGlobalPkgs = true;
            useUserPackages = true;
            users.your-username = {
              imports = [
                ollama-nixos.homeModules.default
              ];

              programs.ollama-cli = {
                enable = true;
                enableTUI = true;
              };
            };
          };

          # Your other system configuration here
          system.stateVersion = "24.05";
        })
      ];
    };
  };
}