#!/usr/bin/python
# -*- coding: utf-8 -*-
import json
import sys
import requests
import xbmc
import xbmcgui
import xbmcplugin

from platform import system as system_name
from random import randint
from subprocess import call as system_call

try:
    import urllib2 as urllib
    from urllib2 import urlparse
except ImportError:
    import urllib.request as urllib
    import urllib.parse as urlparse


xbmc.log(msg="-- Entered addon.py " + sys.argv[0] + " " + sys.argv[1] + " " + sys.argv[2] + " --", level=xbmc.LOGINFO)

_url = sys.argv[0]

_handle = int(sys.argv[1])


xbmcplugin.setPluginCategory(_handle, "category")
xbmcplugin.setContent(_handle, "videos")

li = xbmcgui.ListItem(label="Hello there!")

xbmcplugin.endOfDirectory(_handle)
