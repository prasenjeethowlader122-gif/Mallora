import os
def run(device_id, target, **kwargs):
    return f'Delivering payload via {os.path.basename(__file__)} to {target}'
