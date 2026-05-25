#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WireGuard connection status checking module.
Uses the wg-json script to get connection status in JSON format.
"""

import json
import os
import subprocess

import xbmc
import xbmcgui


WG_JSON_SCRIPT = os.path.join(os.path.dirname(__file__), "..", "wg-json")


def log(msg, level=xbmc.LOGINFO):
    """Log a message using Kodi's logging system."""
    xbmc.log(f"[WireGuard Check Connection] {msg}", level)


def get_wg_json_path():
    """Get the absolute path to the wg-json script."""
    return os.path.abspath(WG_JSON_SCRIPT)


def get_wg_status():
    """
    Get WireGuard connection status as a dictionary.
    Returns a dict with interface names as keys and their config as values,
    or an empty dict if no connections or error.
    """
    wg_json_path = get_wg_json_path()
    
    if not os.path.isfile(wg_json_path):
        log(f"wg-json script not found at {wg_json_path}")
        return {}
    
    try:
        result = subprocess.run(
            [wg_json_path],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode != 0:
            log(f"wg-json failed with return code {result.returncode}: {result.stderr}")
            return {}
        
        if not result.stdout.strip():
            return {}
        
        return json.loads(result.stdout)
    
    except json.JSONDecodeError as e:
        log(f"Failed to parse wg-json output: {e}")
        return {}
    
    except subprocess.TimeoutExpired:
        log("wg-json command timed out")
        return {}
    
    except Exception as e:
        log(f"Unexpected error getting WireGuard status: {e}")
        return {}


def get_active_interface():
    """
    Get the name of the active WireGuard interface, if any.
    Returns the interface name as string, or None if no active connection.
    """
    status = get_wg_status()
    
    if not status:
        return None
    
    interfaces = list(status.keys())
    return interfaces[0] if interfaces else None


def format_status_message():
    """
    Format the current WireGuard status into a human-readable message.
    Returns a tuple of (title, message).
    """
    status = get_wg_status()
    
    if not status:
        return ("WireGuard Status", "No active WireGuard connection")
    
    interface = get_active_interface()
    if not interface:
        return ("WireGuard Status", "No active WireGuard connection")
    
    interface_data = status[interface]
    public_key = interface_data.get("publicKey", "N/A")
    listen_port = interface_data.get("listenPort", "N/A")
    peer_count = len(interface_data.get("peers", {}))
    
    message_lines = [
        f"Interface: {interface}",
        f"Public Key: {public_key}",
        f"Listen Port: {listen_port}",
        f"Active Peers: {peer_count}"
    ]
    
    message = "\n".join(message_lines)
    return ("WireGuard Status", message)


def display_status_dialog():
    """Display a dialog showing the current WireGuard connection status."""
    title, message = format_status_message()
    xbmcgui.Dialog().ok(title, message)
