"""Build the hand-made saved-page fixtures for `read_url.py --file`: one page saved as a browser would, as MHTML (Chrome,
Edge: multipart/related, the page quoted-printable in windows-1252, an image part after it) and as a Safari web archive (a
binary property list with `WebMainResource`). The text is written here; no third-party page.

    python3 tests/fixtures/made/make_saved_pages.py      (from dev/v11; writes saved_page.mhtml and saved_page.webarchive)
"""

import plistlib
import quopri
from pathlib import Path

HERE = Path(__file__).parent
URL = "https://example.org/notes/cafe-hours"
PAGE = ("""<!DOCTYPE html>
<html lang="en"><head><meta charset="windows-1252"><title>Café opening hours</title>
<script type="application/ld+json">{"@type": "Article", "datePublished": "2026-07-01"}</script></head>
<body><h1>Café opening hours</h1>
<p>The café on the corner opens at eight in the morning on weekdays and at nine on Saturdays. It is closed on Sundays
and on public holidays, and the kitchen stops taking orders half an hour before closing time every day.</p>
<p>From 1 July 2026 the café also opens on the first Sunday of each month, from ten until four, with a shorter menu
of soups, sandwiches and cakes. Prices stay the same: a coffee costs 2,80 and a slice of apple cake 3,95.</p>
<p>Groups of more than eight people are asked to book a table a day ahead by phone or at the counter.</p>
</body></html>
""")


def mhtml() -> bytes:
    """The page as one MHTML file: the HTML part first (windows-1252, quoted-printable), then a small image part."""
    boundary = "----MultipartBoundary--made-fixture----"
    html = quopri.encodestring(PAGE.encode("cp1252").replace(b"\n", b"\r\n"))
    parts = [
        f"From: <Saved by a browser>\r\nSnapshot-Content-Location: {URL}\r\nSubject: =?utf-8?Q?Caf=C3=A9_opening_hours?=\r\n"
        f"MIME-Version: 1.0\r\nContent-Type: multipart/related;\r\n\ttype=\"text/html\";\r\n\tboundary=\"{boundary}\"\r\n\r\n",
        f"--{boundary}\r\nContent-Type: text/html; charset=\"windows-1252\"\r\nContent-ID: <frame-main@made>\r\n"
        f"Content-Transfer-Encoding: quoted-printable\r\nContent-Location: {URL}\r\n\r\n",
    ]
    image = (f"\r\n--{boundary}\r\nContent-Type: image/png\r\nContent-Transfer-Encoding: base64\r\n"
             f"Content-Location: https://example.org/logo.png\r\n\r\niVBORw0KGgo=\r\n\r\n--{boundary}--\r\n")
    return parts[0].encode() + parts[1].encode() + html + image.encode()


def webarchive() -> bytes:
    """The page as a Safari web archive: the main resource's bytes (UTF-8), its type, encoding and URL."""
    main = {"WebResourceData": PAGE.replace('charset="windows-1252"', 'charset="utf-8"').encode("utf-8"),
            "WebResourceFrameName": "", "WebResourceMIMEType": "text/html", "WebResourceTextEncodingName": "UTF-8",
            "WebResourceURL": URL}
    sub = {"WebResourceData": b"\x89PNG\r\n\x1a\n", "WebResourceMIMEType": "image/png", "WebResourceURL": "https://example.org/logo.png"}
    return plistlib.dumps({"WebMainResource": main, "WebSubresources": [sub]}, fmt=plistlib.FMT_BINARY)


if __name__ == "__main__":
    (HERE / "saved_page.mhtml").write_bytes(mhtml())
    (HERE / "saved_page.webarchive").write_bytes(webarchive())
    print("wrote saved_page.mhtml and saved_page.webarchive")
