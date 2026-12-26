"""Tests for the HTTP layer."""

import unittest
from unittest import mock

import requests

from nimbasms.http import DEFAULT_TIMEOUT
from nimbasms.http import NimbaHttpClient

URL = 'https://api.nimbasms.com/v1/contacts'


def send(client, **kwargs):
    """Send a request without network access and return the send mock."""
    response = requests.Response()
    response.status_code = 200
    with mock.patch.object(client.session, 'send',
                           return_value=response) as sent:
        client.request('GET', **kwargs)
    return sent


class HttpClientTests(unittest.TestCase):
    """Test the timeout and the logs."""

    def test_default_timeout(self):
        """Requests cannot hang forever unless a longer timeout is chosen."""
        client = NimbaHttpClient()
        self.assertEqual(send(client, url=URL).call_args.kwargs['timeout'],
                         DEFAULT_TIMEOUT)
        sent = send(client, url=URL, timeout=5)
        self.assertEqual(sent.call_args.kwargs['timeout'], 5)

    def test_parameter_values_are_not_logged(self):
        """Phone numbers stay out of the logs."""
        with self.assertLogs('nimbasms', 'INFO') as logs:
            send(NimbaHttpClient(), url=f'{URL}?search=224620000000',
                 params={'search': '224620000001'})
        output = ' '.join(logs.output)
        self.assertIn("params: ['search']", output)
        self.assertNotIn('22462000000', output)


if __name__ == '__main__':
    unittest.main()
