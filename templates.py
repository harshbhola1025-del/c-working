"""
templates.py
------------
Helper module to generate standardized QR code data payloads for:
- Wi-Fi Network Credentials (auto-connect on mobile devices)
- vCard 3.0 (Digital Business Card / Contact)
- Email (mailto:)
- SMS (smsto:)
- Geo Location (geo:)
"""

import urllib.parse


def format_wifi(ssid: str, password: str = "", security: str = "WPA", hidden: bool = False) -> str:
    """
    Format Wi-Fi configuration string standard:
    WIFI:T:<WPA|WEP|nopass>;S:<ssid>;P:<password>;H:<true|false>;;
    """
    sec = security.upper()
    if sec not in ["WPA", "WEP", "NOPASS"]:
        sec = "WPA"

    # Escape special characters in SSID and password: backslash, semicolon, comma, colon
    def escape_val(val: str) -> str:
        for char in [r"\\", ";", ",", ":", '"']:
            val = val.replace(char, f"\\{char}")
        return val

    escaped_ssid = escape_val(ssid)
    escaped_pass = escape_val(password) if sec != "NOPASS" else ""
    hidden_str = "true" if hidden else "false"

    return f"WIFI:T:{sec};S:{escaped_ssid};P:{escaped_pass};H:{hidden_str};;"


def format_vcard(name: str, phone: str = "", email: str = "", org: str = "", title: str = "", url: str = "", note: str = "") -> str:
    """
    Format vCard 3.0 digital business card.
    """
    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"FN:{name}",
        f"N:;{name};;;",
    ]
    if org:
        lines.append(f"ORG:{org}")
    if title:
        lines.append(f"TITLE:{title}")
    if phone:
        lines.append(f"TEL;TYPE=CELL:{phone}")
    if email:
        lines.append(f"EMAIL:{email}")
    if url:
        lines.append(f"URL:{url}")
    if note:
        lines.append(f"NOTE:{note}")
    lines.append("END:VCARD")
    return "\n".join(lines)


def format_email(to: str, subject: str = "", body: str = "") -> str:
    """
    Format standard mailto: link.
    """
    params = {}
    if subject:
        params["subject"] = subject
    if body:
        params["body"] = body
    query = urllib.parse.urlencode(params)
    if query:
        return f"mailto:{to}?{query}"
    return f"mailto:{to}"


def format_sms(phone: str, message: str = "") -> str:
    """
    Format standard smsto: URI.
    """
    if message:
        return f"smsto:{phone}:{message}"
    return f"smsto:{phone}"


def format_geo(latitude: float, longitude: float) -> str:
    """
    Format geo: URI.
    """
    return f"geo:{latitude},{longitude}"


def parse_payload_type(data: str) -> str:
    """
    Detect the type of content in a decoded QR code.
    Returns: 'wifi', 'vcard', 'email', 'sms', 'url', 'geo', or 'text'
    """
    stripped = data.strip()
    if stripped.startswith("WIFI:"):
        return "wifi"
    if stripped.startswith("BEGIN:VCARD"):
        return "vcard"
    if stripped.startswith("mailto:"):
        return "email"
    if stripped.startswith("smsto:") or stripped.startswith("SMS:"):
        return "sms"
    if stripped.startswith("geo:"):
        return "geo"
    if stripped.startswith("http://") or stripped.startswith("https://"):
        return "url"
    return "text"
