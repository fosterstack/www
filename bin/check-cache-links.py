#!/usr/bin/env python3
"""Check, on every pull request, the links a page makes that check-site-rot.py does not read. Standard library only.

  1. a link to fosterstack.com/<path> (https://, http:// or //) must name a page or file in this checkout
  2. a link to github.com/fosterstack/cache... (https://, http:// or //) must answer 200 (the private-advisory form may redirect to a login),
     and when it has a #fragment, the page it answers with must carry that heading id
Links to any other site are not checked: they flake.

Usage: check-cache-links.py [--root DIR] [--github URL]   (default: the checkout, https://github.com)
"""
import argparse
import os
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

SITE = "fosterstack.com"
CACHE = "/fosterstack/cache"
RETRY_WAIT = float(os.environ.get("CACHE_LINKS_RETRY_WAIT", "5"))


class Hrefs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        self.found += [v for k, v in attrs if k == "href" and v]


def fetch(url):
    """(status, body); a failure is tried once more, since GitHub answers wrongly now and then. Status 0: no answer."""
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            status = e.code
        except OSError:
            status = 0
        time.sleep(RETRY_WAIT)
    return status, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--github", default="https://github.com")
    args = ap.parse_args()
    problems = []
    cache_links = {}
    for folder, dirs, files in os.walk(args.root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and not (folder == args.root and d == "held")]
        for name in files:
            if not name.endswith(".html"):
                continue
            page = os.path.join(folder, name)
            parser = Hrefs()
            with open(page, encoding="utf-8") as f:
                parser.feed(f.read())
            for href in parser.found:
                parts = urlsplit(href)
                if parts.scheme not in ("", "http", "https"):
                    continue
                if parts.hostname == SITE:
                    target = os.path.join(args.root, unquote(parts.path).strip("/"))
                    if not (os.path.isfile(os.path.join(target, "index.html")) or os.path.isfile(target)):
                        problems.append("%s links %s, which is not a page or file here" % (page, parts.geturl()))
                elif parts.hostname == "github.com" and (
                        parts.path.lower() == CACHE or parts.path.lower().startswith(CACHE + "/")):
                    cache_links.setdefault((parts.path, parts.query, parts.fragment), page)
    for (path, query, fragment), page in sorted(cache_links.items()):
        path_query = path + ("?" + query if query else "")
        status, body = fetch(args.github + path_query)
        if status != 200:
            problems.append("%s links github.com%s, which answered %s" % (page, path_query, status or "nothing"))
        elif fragment and ('"' in unquote(fragment) or 'id="user-content-%s"' % unquote(fragment) not in body):
            problems.append("%s links github.com%s#%s, but that heading is not on the page" % (page, path, fragment))
    for line in problems:
        print("FAIL " + line)
    print("%d cache links checked, %d problem%s" % (len(cache_links), len(problems), "" if len(problems) == 1 else "s"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
