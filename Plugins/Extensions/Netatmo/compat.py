#!/usr/bin/python
# -*- coding: utf-8 -*-
#  Netatmo for Dreambox-Enigma2
#  Python 2 / Python 3 compatibility helpers
#
#  This module centralizes everything that differs between Python 2
#  and Python 3 (urllib layout, thread module name, text/byte string
#  handling) so the rest of the plugin can be written once and run
#  unmodified on both interpreters.
#
import sys

PY2 = sys.version_info[0] == 2

if PY2:
    text_type = unicode  # noqa: F821  (only ever evaluated under Python 2)
    from urllib2 import Request, urlopen, HTTPError  # noqa: F401
    from urllib import urlencode  # noqa: F401
    from thread import start_new_thread  # noqa: F401
else:
    text_type = str
    from urllib.request import Request, urlopen  # noqa: F401
    from urllib.error import HTTPError  # noqa: F401
    from urllib.parse import urlencode  # noqa: F401
    from _thread import start_new_thread  # noqa: F401


def to_native_str(value):
    """
    Return the string type expected by the Enigma2 GUI on the running
    interpreter: a utf-8 encoded byte string ('str') under Python 2,
    unchanged 'str' under Python 3. Mirrors the .encode('utf8') calls
    that Python 2 GUI code traditionally needed.
    """
    if PY2 and isinstance(value, text_type):
        return value.encode("utf8")
    return value
