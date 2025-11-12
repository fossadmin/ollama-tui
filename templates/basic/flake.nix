{
  description = "Basic Ollama setup";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    ollama-nixos.url = "github:your-repo/ollama-nixos-setup";
  };

  outputs = { nixpkgs, ollama-nixos, ... }: {
    nixosConfigurations.your-hostname = nixpkgs.lib.nixosSystem {
      system = "x86_64-linux";
      modules = [
        # Import the basic Ollama module
        ollama-nixos.nixosModules.ollama

        # Your system configuration
        ({ config, ... }: {
          services.ollama = {
            enable = true;
            acceleration = "cpu"; # Change to "cuda" for NVIDIA, "rocm" for AMD
            models = [ "tinyllama" ];
          };

          # Your other system configuration here
          system.stateVersion = "24.05";
        })
      ];
    };
  };
}