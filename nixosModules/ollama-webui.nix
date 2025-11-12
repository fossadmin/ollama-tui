{ config, lib, pkgs, ... }:

with lib;

let
  cfg = config.services.ollama-webui;
in
{
  options.services.ollama-webui = {
    enable = mkEnableOption "Open WebUI for Ollama";

    package = mkOption {
      type = types.package;
      default = pkgs.open-webui;
      description = "The Open WebUI package to use.";
    };

    host = mkOption {
      type = types.str;
      default = "127.0.0.1";
      description = "Host to bind to.";
    };

    port = mkOption {
      type = types.port;
      default = 8080;
      description = "Port to listen on.";
    };

    ollamaUrl = mkOption {
      type = types.str;
      default = "http://127.0.0.1:11434";
      description = "URL of the Ollama service.";
    };

    openFirewall = mkOption {
      type = types.bool;
      default = false;
      description = "Whether to open the firewall for Open WebUI.";
    };

    environment = mkOption {
      type = types.attrsOf types.str;
      default = {};
      description = "Additional environment variables.";
    };
  };

  config = mkIf cfg.enable {
    # Enable Open WebUI service
    services.open-webui = {
      enable = true;
      inherit (cfg) host port;
      environment = {
        OLLAMA_BASE_URL = cfg.ollamaUrl;
      } // cfg.environment;
    };

    # Open firewall if requested
    networking.firewall.allowedTCPPorts = mkIf cfg.openFirewall [ cfg.port ];
  };
}