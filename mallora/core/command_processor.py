import importlib
import logging
import uuid
import datetime
import json
import os
import re
from mallora.encryption.session_manager import SessionManager
from mallora.mqtt_c2.mqtt_client import MqttC2Client

class CommandProcessor:
    def __init__(self, device_manager, tasks_file=None):
        self.device_manager = device_manager

        # Use home directory for data persistence in a real package
        if tasks_file is None:
            data_dir = os.path.join(os.path.expanduser("~"), ".mallora")
            os.makedirs(data_dir, exist_ok=True)
            self.tasks_file = os.path.join(data_dir, "tasks.json")
        else:
            self.tasks_file = tasks_file

        self.tasks = self._load_tasks()
        self.session_manager = SessionManager()
        self.mqtt_client = None # Don't start MQTT in constructor

    def _load_tasks(self):
        if os.path.exists(self.tasks_file):
            try:
                with open(self.tasks_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def _save_tasks(self):
        os.makedirs(os.path.dirname(self.tasks_file), exist_ok=True)
        with open(self.tasks_file, 'w') as f:
            json.dump(self.tasks, f, indent=4)

    def _sanitize_name(self, name):
        return re.sub(r'[^a-zA-Z0-9_]', '', name)

    def process_command(self, device_id, command_type, module_name, **kwargs):
        command_type = self._sanitize_name(command_type)
        module_name = self._sanitize_name(module_name)

        if command_type not in ['exploits', 'delivery']:
            device = self.device_manager.get_device(device_id)
            if not device:
                return {"status": "error", "message": f"Device {device_id} not found"}

        task_id = str(uuid.uuid4())
        self.tasks[task_id] = {
            "device_id": device_id,
            "type": command_type,
            "module": module_name,
            "status": "pending",
            "timestamp": datetime.datetime.now().isoformat()
        }

        try:
            full_module_path = f"mallora.{command_type}.{module_name}"
            module = importlib.import_module(full_module_path)

            if hasattr(module, 'run'):
                raw_result = module.run(device_id=device_id, **kwargs)

                # Real integration of Session/Encryption
                session_id, key = self.session_manager.create_session(device_id)
                encrypted_result = self.session_manager.encrypt_data(key, json.dumps(raw_result).encode()).hex()

                # Lazy start MQTT only when needed
                if not self.mqtt_client:
                    self.mqtt_client = MqttC2Client()
                    self.mqtt_client.start()

                self.mqtt_client.send_command(device_id, {"task_id": task_id, "module": module_name})

                self.tasks[task_id]["status"] = "completed"
                self.tasks[task_id]["result"] = {
                    "data": encrypted_result,
                    "session_id": session_id
                }
                self._save_tasks()
                return {"status": "success", "task_id": task_id, "data": raw_result}
            else:
                self.tasks[task_id]["status"] = "failed"
                self._save_tasks()
                return {"status": "error", "message": f"Module {module_name} has no run() function"}
        except ImportError as e:
            self.tasks[task_id]["status"] = "failed"
            self._save_tasks()
            return {"status": "error", "message": f"Module {module_name} not found: {str(e)}"}
        except Exception as e:
            self.tasks[task_id]["status"] = "failed"
            self._save_tasks()
            return {"status": "error", "message": str(e)}

    def list_tasks(self):
        return self.tasks

    def shutdown(self):
        if self.mqtt_client:
            self.mqtt_client.stop()
