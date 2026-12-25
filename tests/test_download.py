"""Mock all network and backoff; acquisition never touches a real endpoint."""
import hashlib
import http.client
import io
from pathlib import Path
import sys
import tempfile
import unittest
import urllib.error
from unittest.mock import patch

sys.path.insert(0, str(Path('scripts').resolve()))
from download import download, read_url


class DownloadTests(unittest.TestCase):
    entry = dict(url='https://example.test/input', size=2, sha256=hashlib.sha256(b'ok').hexdigest())

    def test_transient_failures_retry_and_verify(self):
        for error in (urllib.error.URLError('connection'), TimeoutError(), ConnectionResetError(),
                      http.client.IncompleteRead(b'x'),
                      *[urllib.error.HTTPError(self.entry['url'], c, 'test', {}, None) for c in (429, 500, 503)]):
            with self.subTest(error=error), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'input'
                with patch('download.urllib.request.urlopen', side_effect=[error, error, io.BytesIO(b'ok')]) as network, \
                        patch('download.time.sleep') as sleep:
                    download(self.entry, path)
                self.assertEqual(path.read_bytes(), b'ok')
                self.assertEqual(network.call_count, 3)
                self.assertEqual([c.args[0] for c in sleep.call_args_list], [1, 2])

    def test_nonretryable_4xx_fail_once(self):
        for code in (400, 401, 403, 404, 408):
            with tempfile.TemporaryDirectory() as tmp, \
                    patch('download.urllib.request.urlopen', side_effect=urllib.error.HTTPError(
                        self.entry['url'], code, 'test', {}, None)) as network, patch('download.time.sleep') as sleep:
                with self.assertRaises(urllib.error.HTTPError):
                    download(self.entry, Path(tmp) / 'input')
                self.assertEqual(network.call_count, 1)
                sleep.assert_not_called()

    def test_exhaustion_and_bad_bytes_never_leave_artifact(self):
        for replies in ([TimeoutError()] * 3, [io.BytesIO(b'bad size')], [io.BytesIO(b'no')],
                        [TimeoutError(), io.BytesIO(b'no')]):
            with tempfile.TemporaryDirectory() as tmp, \
                    patch('download.urllib.request.urlopen', side_effect=replies) as network, \
                    patch('download.time.sleep'):
                path = Path(tmp) / 'input'
                with self.assertRaises((TimeoutError, ValueError)):
                    download(self.entry, path)
                self.assertFalse(path.exists())
                self.assertEqual(network.call_count, len(replies))

    def test_proposal_reads_retry_without_inventing_existing_pins(self):
        with patch('download.urllib.request.urlopen', side_effect=[TimeoutError(), io.BytesIO(b'new')]) as network, \
                patch('download.time.sleep'):
            self.assertEqual(read_url('https://example.test/metadata'), b'new')
            self.assertEqual(network.call_count, 2)
