#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WireGuard Server Selector - Kodi Plugin
Main entry point for the WireGuard VPN connection plugin.
"""

import sys

import xbmc
import xbmcgui
import xbmcplugin

from libs import check_connection
from libs import list_available_connections
from libs import set_connection


_url = sys.argv[0]
_handle = int(sys.argv[1])


def log(msg, level=xbmc.LOGINFO):
    """Log a message using Kodi's logging system."""
    xbmc.log(f"[WireGuard Plugin] {msg}", level)


def show_notification(title, message):
    """Show a Kodi notification popup."""
    xbmcgui.Dialog().notification(title, message, xbmcgui.NOTIFICATION_INFO, 5000)


def check_status():
    """Handle the 'Check Connection Status' action."""
    log("Checking WireGuard connection status")
    check_connection.display_status_dialog()


def connect_to_vpn():
    """Handle the 'Connect to VPN' action."""
    log("Listing available WireGuard profiles")
    
    configs = list_available_connections.get_wg_configs()
    
    if not configs:
        log("No WireGuard profiles found")
        xbmcgui.Dialog().ok("WireGuard", "No WireGuard profiles found in /etc/wireguard/")
        return
    
    log(f"Found {len(configs)} profiles: {configs}")
    
    # Show selection dialog
    selected_index = xbmcgui.Dialog().select(
        "Select WireGuard Profile",
        configs
    )
    
    if selected_index == -1:
        # User cancelled
        log("User cancelled profile selection")
        return
    
    selected_profile = configs[selected_index]
    log(f"User selected profile: {selected_profile}")
    
    # Validate the profile
    if not list_available_connections.validate_config(selected_profile):
        log(f"Profile {selected_profile} is invalid or inaccessible")
        xbmcgui.Dialog().ok("WireGuard", f"Profile '{selected_profile}' is not accessible")
        return
    
    # Show confirmation
    confirmed = xbmcgui.Dialog().yesno(
        "WireGuard",
        f"Connect to profile '{selected_profile}'?"
    )
    
    if not confirmed:
        log("User cancelled connection")
        return
    
    # Activate the connection
    log(f"Activating profile: {selected_profile}")
    success, message = set_connection.activate_connection(selected_profile)
    
    if success:
        log(f"Successfully activated profile: {selected_profile}")
        show_notification("WireGuard", f"Connected to {selected_profile}")
    
    else:
        log(f"Failed to activate profile: {message}")
        show_notification("WireGuard", f"Connection failed: {message}")


def router(paramstring):
    """
    Router function to handle different plugin actions.
    
    paramstring format: action=<action_name>
    """
    params = dict(paramstring)
    action = params.get("action", "")
    
    log(f"Routing action: {action}")
    
    if action == "check_status":
        check_status()
    
    elif action == "connect_vpn":
        connect_to_vpn()
    
    else:
        # Show main menu
        show_main_menu()


def show_main_menu():
    """Display the main plugin menu with options."""
    log("Showing main menu")
    
    xbmcplugin.setPluginCategory(_handle, "WireGuard VPN")
    xbmcplugin.setContent(_handle, "files")
    
    # Option 1: Check Connection Status
    li = xbmcgui.ListItem(label="Check Connection Status")
    li.setArt({"icon": "DefaultAddonProgram.png"})
    li.setInfo("video", {"title": "Check Connection Status", "genre": "Check current WireGuard connection status"})
    url = f"{_url}?action=check_status"
    xbmcplugin.addDirectoryItem(_handle, url, li, isFolder=False)
    
    # Option 2: Connect to VPN
    li = xbmcgui.ListItem(label="Connect to VPN")
    li.setArt({"icon": "DefaultAddonProgram.png"})
    li.setInfo("video", {"title": "Connect to VPN", "genre": "Select and connect to a WireGuard profile"})
    url = f"{_url}?action=connect_vpn"
    xbmcplugin.addDirectoryItem(_handle, url, li, isFolder=False)
    
    xbmcplugin.addSortMethod(_handle, xbmcplugin.SORT_METHOD_NONE)
    xbmcplugin.endOfDirectory(_handle)


def main():
    """Main entry point for the plugin."""
    log(f"Plugin started with argv: {sys.argv}")
    
    try:
        paramstring = sys.argv[2][1:]  # Skip the leading '?'
    
    except IndexError:
        paramstring = ""
    
    router(paramstring)



main()
