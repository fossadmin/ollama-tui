{ config, lib, pkgs, ... }:

with lib;

let
  cfg = config.services.ollama-complete;
in
{
  options.services.ollama-complete = {
    enable = mkEnableOption "Complete Ollama setup with CLI, RAG, and TUI";

    # Ollama service options
    acceleration = mkOption {
      type = types.nullOr (types.enum [ "cuda" "rocm" "cpu" ]);
      default = null;
      description = "Acceleration to use for Ollama.";
    };

    models = mkOption {
      type = types.listOf types.str;
      default = [ "tinyllama" ];
      description = "List of models to pull on startup.";
    };

    # Open WebUI options
    enableWebUI = mkOption {
      type = types.bool;
      default = false;
      description = "Enable Open WebUI interface.";
    };

    webUIPort = mkOption {
      type = types.port;
      default = 8080;
      description = "Port for Open WebUI.";
    };

    # CLI tools options
    enableCLI = mkOption {
      type = types.bool;
      default = true;
      description = "Install Ollama CLI tools system-wide.";
    };

    enableTUI = mkOption {
      type = types.bool;
      default = true;
      description = "Install Ollama TUI system-wide.";
    };

    # Firewall options
    openFirewall = mkOption {
      type = types.bool;
      default = false;
      description = "Open firewall for Ollama and WebUI.";
    };
  };

  config = mkIf cfg.enable {
    # Import the base Ollama module
    imports = [
      ./ollama.nix
      (mkIf cfg.enableWebUI ./ollama-webui.nix)
    ];

    # Configure Ollama service
    services.ollama = {
      enable = true;
      inherit (cfg) acceleration models;
      openFirewall = cfg.openFirewall;
    };

    # Configure WebUI if enabled
    services.ollama-webui = mkIf cfg.enableWebUI {
      enable = true;
      port = cfg.webUIPort;
      openFirewall = cfg.openFirewall;
    };

    # Install CLI tools system-wide
    environment.systemPackages = with pkgs; []
      ++ (optionals cfg.enableCLI [
        # CLI tools would be added here when packaged
      ])
      ++ (optionals cfg.enableTUI [
        # TUI would be added here when packaged
      ]);

    # Enable direnv for development
    programs.direnv = {
      enable = true;
      nix-direnv.enable = true;
    };
  };
}