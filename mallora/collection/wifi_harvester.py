import os
def run(device_id, **kwargs):
    return f'Running {os.path.basename(__file__)} on {device_id}'
