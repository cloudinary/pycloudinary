import unittest

import cloudinary
from cloudinary import uploader
from cloudinary.cache import responsive_breakpoints_cache
from cloudinary.cache.adapter.key_value_cache_adapter import KeyValueCacheAdapter
from cloudinary.cache.storage.file_system_key_value_storage import FileSystemKeyValueStorage
from test.cache.storage.dummy_cache_storage import DummyCacheStorage
from test.helper_test import UNIQUE_TEST_ID, patch


class ResponsiveBreakpointsCacheTest(unittest.TestCase):
    public_id = UNIQUE_TEST_ID
    breakpoints = [100, 200, 300, 399]

    def setUp(self):
        self.cache = responsive_breakpoints_cache.instance
        self.cache.set_cache_adapter(KeyValueCacheAdapter(DummyCacheStorage()))

    def test_rb_cache_set_get(self):
        self.cache.set(self.public_id, self.breakpoints)

        res = self.cache.get(self.public_id)

        self.assertEqual(self.breakpoints, res)

    def test_rb_cache_set_invalid_breakpoints(self):
        with self.assertRaises(ValueError):
            self.cache.set(self.public_id, "Not breakpoints at all")

    def test_rb_cache_delete(self):
        self.cache.set(self.public_id, self.breakpoints)

        self.cache.delete(self.public_id)

        res = self.cache.get(self.public_id)

        self.assertIsNone(res)

    def test_rb_cache_flush_all(self):
        self.cache.set(self.public_id, self.breakpoints)

        self.cache.flush_all()

        res = self.cache.get(self.public_id)

        self.assertIsNone(res)

    def test_rb_cache_disabled(self):
        self.cache._cache_adapter = None

        self.assertFalse(self.cache.enabled)

        self.assertFalse(self.cache.set(self.public_id, self.breakpoints))
        self.assertIsNone(self.cache.get(self.public_id))
        self.assertFalse(self.cache.delete(self.public_id))
        self.assertFalse(self.cache.flush_all())

    def test_rb_cache_filesystem_storage(self):
        self.cache.set_cache_adapter(KeyValueCacheAdapter(FileSystemKeyValueStorage(None)))

        res = None
        try:
            self.cache.set(self.public_id, self.breakpoints)
            res = self.cache.get(self.public_id)
        finally:
            self.cache.delete(self.public_id)

        self.assertEqual(self.breakpoints, res)

    def tearDown(self):
        cloudinary.reset_config()

    @patch("cloudinary.uploader.call_api")
    def test_upload_use_cache_false_does_not_write_cache(self, mock_call_api):
        mock_call_api.return_value = {
            "public_id": self.public_id,
            "type": "upload",
            "resource_type": "image",
            "responsive_breakpoints": [
                {
                    "transformation": "c_scale,w_200",
                    "breakpoints": [
                        {"width": 200, "url": "https://res.cloudinary.com/demo/image/upload/c_scale,w_200/sample.png"},
                        {"width": 100, "url": "https://res.cloudinary.com/demo/image/upload/c_scale,w_100/sample.png"},
                    ],
                }
            ],
        }

        cloudinary.config(use_cache=False)
        uploader.upload("file", use_cache=False)
        self.assertIsNone(
            self.cache.get(self.public_id, raw_transformation="c_scale,w_200", format="png")
        )

        cloudinary.config(use_cache=True)
        uploader.upload("file", use_cache=False)
        self.assertIsNone(
            self.cache.get(self.public_id, raw_transformation="c_scale,w_200", format="png")
        )

    @patch("cloudinary.uploader.call_api")
    def test_explicit_use_cache_false_does_not_write_cache(self, mock_call_api):
        mock_call_api.return_value = {
            "public_id": self.public_id,
            "type": "upload",
            "resource_type": "image",
            "responsive_breakpoints": [
                {
                    "transformation": "c_scale,w_200",
                    "breakpoints": [
                        {"width": 200, "url": "https://res.cloudinary.com/demo/image/upload/c_scale,w_200/sample.png"},
                    ],
                }
            ],
        }

        cloudinary.config(use_cache=True)
        uploader.explicit(self.public_id, use_cache=False)
        self.assertIsNone(
            self.cache.get(self.public_id, raw_transformation="c_scale,w_200", format="png")
        )

    @patch("cloudinary.uploader.call_api")
    def test_upload_use_cache_none_and_true(self, mock_call_api):
        mock_call_api.return_value = {
            "public_id": self.public_id,
            "type": "upload",
            "resource_type": "image",
            "responsive_breakpoints": [
                {
                    "transformation": "c_scale,w_200",
                    "breakpoints": [
                        {"width": 200, "url": "https://res.cloudinary.com/demo/image/upload/c_scale,w_200/sample.png"},
                        {"width": 100, "url": "https://res.cloudinary.com/demo/image/upload/c_scale,w_100/sample.png"},
                    ],
                }
            ],
        }

        cloudinary.config(use_cache=False)
        uploader.upload("file", use_cache=None)
        self.assertIsNone(
            self.cache.get(self.public_id, raw_transformation="c_scale,w_200", format="png")
        )

        uploader.upload("file", use_cache=True)
        self.assertEqual(
            [200, 100],
            self.cache.get(self.public_id, raw_transformation="c_scale,w_200", format="png"),
        )

        self.cache.flush_all()
        cloudinary.config(use_cache=True)
        uploader.upload("file")
        self.assertEqual(
            [200, 100],
            self.cache.get(self.public_id, raw_transformation="c_scale,w_200", format="png"),
        )

        self.cache.flush_all()
        uploader.upload("file", use_cache=None)
        self.assertEqual(
            [200, 100],
            self.cache.get(self.public_id, raw_transformation="c_scale,w_200", format="png"),
        )


