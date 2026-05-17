import json
import os

class DeviceManager:
    def __init__(self, data_dir=None):
        if data_dir is None:
            self.data_dir = os.path.join(os.path.expanduser("~"), ".mallora")
        else:
            self.data_dir = data_dir

        self.devices_file = os.path.join(self.data_dir, "devices.json")
        os.makedirs(self.data_dir, exist_ok=True)
        self.devices = self._load_devices()

    def _load_devices(self):
        if os.path.exists(self.devices_file):
            try:
                with open(self.devices_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def _save_devices(self):
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self.devices_file, 'w') as f:
            json.dump(self.devices, f, indent=4)

    def add_device(self, device_id, info):
        self.devices[device_id] = info
        self._save_devices()

    def get_device(self, device_id):
        return self.devices.get(device_id)

    def list_devices(self):
        return self.devices

    def remove_device(self, device_id):
        if device_id in self.devices:
            del self.devices[device_id]
            self._save_devices()
            return True
        return False
