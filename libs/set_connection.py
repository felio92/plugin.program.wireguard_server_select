#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WireGuard connection management module.
Handles activating and deactivating VPN connections via wg-quick.
"""

import os
import re
import subprocess

import xbmc


WG_QUICK_CMD = "wg-quick"


def log(msg, level=xbmc.LOGINFO):
    """Log a message using Kodi's logging system."""
    xbmc.log(f"[WireGuard Set Connection] {msg}", level)


def is_valid_profile_name(profile_name):
    """
    Validate a profile name to prevent command injection.
    Only allows alphanumeric characters, hyphens, and underscores.
    """
    if not profile_name:
        return False
    return bool(re.match(r"^[a-zA-Z0-9_-]+$", profile_name))


def find_wg_quick():
    """
    Find the wg-quick executable path.
    Returns the path as string, or None if not found.
    """
    possible_paths = [
        "/usr/bin/wg-quick",
        "/usr/sbin/wg-quick",
        "/usr/local/bin/wg-quick",
        "/usr/local/sbin/wg-quick",
        WG_QUICK_CMD
    ]
    
    for path in possible_paths:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    
    return None


def run_wg_command(args, timeout=30):
    """
    Execute a wg-quick command with sudo.
    Args is a list of arguments to pass to wg-quick.
    Returns a tuple of (success: bool, message: str).
    """
    wg_quick_path = find_wg_quick()
    
    if not wg_quick_path:
        log("wg-quick not found in system")
        return (False, "wg-quick utility not found")
    
    cmd = ["sudo", wg_quick_path] + args
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        if result.returncode == 0:
            log(f"Command succeeded: {' '.join(cmd)}")
            return (True, result.stdout.strip() or "Success")
        
        else:
            error_msg = result.stderr.strip() or result.stdout.strip() or "Unknown error"
            log(f"Command failed with code {result.returncode}: {error_msg}")
            return (False, f"Command failed: {error_msg}")
    
    except subprocess.TimeoutExpired:
        log(f"Command timed out: {' '.join(cmd)}")
        return (False, "Command timed out")
    
    except PermissionError:
        log("Permission denied running wg-quick (sudo required)")
        return (False, "Permission denied. Ensure passwordless sudo is configured for wg-quick")
    
    except FileNotFoundError:
        log("sudo or wg-quick not found")
        return (False, "sudo or wg-quick utility not found")
    
    except Exception as e:
        log(f"Unexpected error: {e}")
        return (False, f"Unexpected error: {str(e)}")


def is_connected():
    """
    Check if any WireGuard connection is currently active.
    Returns the interface name if connected, None otherwise.
    """
    from .check_connection import get_active_interface
    return get_active_interface()


def deactivate_connection(profile_name):
    """
    Deactivate a WireGuard connection.
    Returns a tuple of (success: bool, message: str).
    """
    if not is_valid_profile_name(profile_name):
        log(f"Invalid profile name: {profile_name}")
        return (False, "Invalid profile name")
    
    return run_wg_command(["down", profile_name])


def activate_connection(profile_name):
    """
    Activate a WireGuard connection.
    If another connection is active, deactivate it first.
    Returns a tuple of (success: bool, message: str).
    """
    if not is_valid_profile_name(profile_name):
        log(f"Invalid profile name: {profile_name}")
        return (False, "Invalid profile name")
    
    active_interface = is_connected()
    if active_interface:
        log(f"Deactivating existing connection: {active_interface}")
        success, message = deactivate_connection(active_interface)
        if not success:
            log(f"Failed to deactivate existing connection: {message}")
            return (False, f"Failed to disconnect from {active_interface}: {message}")
    
    log(f"Activating connection: {profile_name}")
    return run_wg_command(["up", profile_name])
