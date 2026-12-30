import unittest

import cloudinary
from cloudinary import api
from cloudinary.api_client.call_api import call_api, call_json_api, _call_api
from test.helper_test import get_headers, URLLIB3_REQUEST, patch, http_response_mock
from test.test_config import CLOUD_NAME, API_KEY, API_SECRET

MOCK_RESPONSE = http_response_mock(body='{"status": "ok"}')
CUSTOM_USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
    'AppleWebKit/537.36 (KHTML, like Gecko) '
    'Chrome/58.0.3029.110 Safari/537.3'
)


class CallApiExtraHeadersTest(unittest.TestCase):
    def setUp(self):
        cloudinary.config(cloud_name=CLOUD_NAME, api_key=API_KEY, api_secret=API_SECRET)

    @patch(URLLIB3_REQUEST)
    def test_visual_search_extra_headers(self, mocker):
        """Admin API calls routed through call_api should support extra_headers"""
        mocker.return_value = MOCK_RESPONSE

        api.visual_search(
            image_url='https://example.com/sample.jpg',
            extra_headers={'User-Agent': CUSTOM_USER_AGENT, 'X-Custom': 'value'}
        )

        headers = get_headers(mocker)
        self.assertEqual(headers.get('User-Agent'), CUSTOM_USER_AGENT)
        self.assertEqual(headers.get('X-Custom'), 'value')

    @patch(URLLIB3_REQUEST)
    def test_call_json_api_extra_headers(self, mocker):
        """call_json_api with extra_headers should preserve Content-Type and add extra_headers"""
        mocker.return_value = MOCK_RESPONSE

        call_json_api('POST', ['test'], {'a': 1}, extra_headers={'X-Custom': 'value'})

        headers = get_headers(mocker)
        self.assertEqual(headers.get('Content-Type'), 'application/json')
        self.assertEqual(headers.get('X-Custom'), 'value')

    @patch(URLLIB3_REQUEST)
    def test_call_api_empty_and_none_extra_headers(self, mocker):
        """extra_headers=None and extra_headers={} should preserve default headers"""
        mocker.return_value = MOCK_RESPONSE

        call_api('GET', ['ping'], {}, extra_headers=None)
        headers_none = get_headers(mocker)
        self.assertEqual(headers_none.get('user-agent'), cloudinary.get_user_agent())

        call_api('GET', ['ping'], {}, extra_headers={})
        headers_empty = get_headers(mocker)
        self.assertEqual(headers_empty.get('user-agent'), cloudinary.get_user_agent())

    @patch(URLLIB3_REQUEST)
    def test_call_api_does_not_mutate_headers_arg(self, mocker):
        """Passing both headers and extra_headers should not mutate caller's headers dict"""
        mocker.return_value = MOCK_RESPONSE
        caller_headers = {'X-Existing': '1'}

        _call_api('GET', ['ping'], params={}, headers=caller_headers, extra_headers={'X-Extra': '2'})

        self.assertEqual(caller_headers, {'X-Existing': '1'})
        headers = get_headers(mocker)
        self.assertEqual(headers.get('X-Existing'), '1')
        self.assertEqual(headers.get('X-Extra'), '2')


if __name__ == '__main__':
    unittest.main()
