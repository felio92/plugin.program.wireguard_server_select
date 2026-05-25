#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WireGuard profile discovery module.
Scans /etc/wireguard/ for available .conf files.
"""

import os

import xbmc


WG_DIR = "/etc/wireguard/"


def log(msg, level=xbmc.LOGINFO):
    """Log a message using Kodi's logging system."""
    xbmc.log(f"[WireGuard List Connections] {msg}", level)


def get_wg_configs(wg_dir=WG_DIR):
    """
    Get a sorted list of available WireGuard profile names.
    Excludes files that don't end in .conf.
    Returns a list of profile names without the .conf extension.
    """
    if not os.path.isdir(wg_dir):
        log(f"WireGuard directory not found: {wg_dir}")
        return []
    
    configs = []
    
    try:
        for filename in os.listdir(wg_dir):
            if filename.endswith(".conf"):
                profile_name = filename[:-5]
                configs.append(profile_name)
    
    except PermissionError:
        log(f"Permission denied reading {wg_dir}")
        return []
    
    except Exception as e:
        log(f"Error listing WireGuard configs: {e}")
        return []
    
    return sorted(configs)


def validate_config(config_name, wg_dir=WG_DIR):
    """
    Check if a WireGuard configuration file exists and is readable.
    Returns True if valid, False otherwise.
    """
    config_path = os.path.join(wg_dir, f"{config_name}.conf")
    
    if not os.path.isfile(config_path):
        return False
    
    try:
        with open(config_path, "r") as f:
            pass
        return True
    
    except (PermissionError, IOError):
        return False
