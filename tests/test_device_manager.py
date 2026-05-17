import unittest
import os
import shutil
from mallora.core.device_manager import DeviceManager

class TestDeviceManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = "test_data"
        self.dm = DeviceManager(data_dir=self.test_dir)

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_add_get_device(self):
        self.dm.add_device("d1", {"platform": "ios"})
        device = self.dm.get_device("d1")
        self.assertEqual(device["platform"], "ios")

    def test_list_devices(self):
        self.dm.add_device("d1", {"platform": "ios"})
        self.dm.add_device("d2", {"platform": "android"})
        devs = self.dm.list_devices()
        self.assertEqual(len(devs), 2)

    def test_remove_device(self):
        self.dm.add_device("d1", {"platform": "ios"})
        self.assertTrue(self.dm.remove_device("d1"))
        self.assertIsNone(self.dm.get_device("d1"))

if __name__ == "__main__":
    unittest.main()
