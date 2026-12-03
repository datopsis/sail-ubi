"""Bounded HTTPS downloads; retry transport/429/5xx failures, never bad bytes."""
import http.client
import time
import urllib.error
import urllib.request

from locklib import verify


def retryable(error):
    return not isinstance(error, urllib.error.HTTPError) or error.code == 429 or 500 <= error.code < 600


def read_url(request):
    """For lock-proposal metadata without existing pins; callers record new pins."""
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.IncompleteRead) as error:
            if not retryable(error) or attempt == 2:
                raise
            time.sleep(2 ** attempt)


def download(entry, path):
    if not entry['url'].startswith('https://'):
        raise ValueError('HTTPS required')
    for attempt in range(3):
        try:
            with urllib.request.urlopen(entry['url'], timeout=120) as response:
                path.write_bytes(response.read())
            verify(path, entry)
            return
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.IncompleteRead) as error:
            path.unlink(missing_ok=True)
            if not retryable(error):
                raise
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
        except Exception:
            path.unlink(missing_ok=True)
            raise
