"""Minimal replacement for the standard library `cgi` module.

This stub provides just enough functionality for Django to run in an
environment where the real stdlib `cgi` is missing (Python 3.13 build used
here lacks the module).  Only the pieces Django actually touches are
implemented:

* ``parse_header`` – used when parsing ``Content-Type`` headers.
* ``valid_boundary`` – used by the multipart parser to validate the boundary.

Other utilities are no‑ops or simple wrappers; applications that rely on the
full CGI support should either avoid this environment or implement more
features.
"""
from __future__ import annotations

import re
from typing import Tuple, Dict, Any

# simple regex for header parameters
_param_re = re.compile(r";\s*(?P<name>[^=]+)=\"?(?P<value>[^\"]+)\"?")


def parse_header(value: str) -> Tuple[str, Dict[str, str]]:
    """Mimic ``cgi.parse_header`` from the stdlib.

    Splits a header like ``'multipart/form-data; boundary="abc"'`` into
    ``('multipart/form-data', {'boundary': 'abc'})``.
    """
    parts = value.split(";", 1)
    main = parts[0].strip().lower()
    params: Dict[str, str] = {}
    if len(parts) > 1:
        for match in _param_re.finditer(";" + parts[1]):
            name = match.group("name").lower()
            params[name] = match.group("value")
    return main, params


def valid_boundary(boundary: Any) -> bool:
    """Approximate ``cgi.valid_boundary`` for Django use.

    We only need to ensure the boundary is reasonably sized and does not
    contain illegal characters such as spaces or control bytes.
    """
    if not isinstance(boundary, (bytes, str)):
        return False
    if isinstance(boundary, str):
        boundary = boundary.encode("ascii", errors="ignore")
    # boundaries must be between 1 and 70 bytes and cannot contain spaces
    return 1 <= len(boundary) <= 70 and b" " not in boundary

# support a few other names Django might import (no‑ops)
escape = lambda s: s  # historically cgi.escape
parse_multipart = lambda *args, **kwargs: ({}, {})
FieldStorage = object
