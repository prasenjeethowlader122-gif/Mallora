import unittest
import os
import shutil
from mallora.core.device_manager import DeviceManager
from mallora.core.command_processor import CommandProcessor

class TestCommandProcessor(unittest.TestCase):
    def setUp(self):
        self.test_dir = "test_data_cp"
        self.dm = DeviceManager(data_dir=self.test_dir)
        self.cp = CommandProcessor(self.dm, tasks_file=os.path.join(self.test_dir, "tasks.json"))
        self.dm.add_device("d1", {"platform": "ios"})

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_process_command_success(self):
        # We need a real module to test against. location.py should work.
        result = self.cp.process_command("d1", "collection", "location")
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["data"]["device_id"], "d1")

    def test_process_command_device_not_found(self):
        result = self.cp.process_command("nonexistent", "collection", "location")
        self.assertEqual(result["status"], "error")
        self.assertIn("not found", result["message"])

    def test_list_tasks(self):
        self.cp.process_command("d1", "collection", "location")
        tasks = self.cp.list_tasks()
        self.assertEqual(len(tasks), 1)

if __name__ == "__main__":
    unittest.main()
