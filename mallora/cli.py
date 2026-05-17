import click
import json
import sys
import time
from mallora.core.device_manager import DeviceManager
from mallora.core.command_processor import CommandProcessor

device_manager = DeviceManager()
command_processor = CommandProcessor(device_manager)

def print_table(headers, rows):
    if not rows:
        click.echo("No data available.")
        return

    # Calculate widths
    widths = [len(h) for h in headers]
    for row in rows:
        for i, val in enumerate(row):
            widths[i] = max(widths[i], len(str(val)))

    # Print header
    header_line = "  ".join(h.upper().ljust(widths[i]) for i, h in enumerate(headers))
    click.echo(header_line)
    click.echo("-" * (sum(widths) + 2 * (len(headers) - 1)))

    # Print rows
    for row in rows:
        line = "  ".join(str(val).ljust(widths[i]) for i, val in enumerate(row))
        click.echo(line)

@click.group(context_settings={"help_option_names": ["-h", "--help"]})
def main():
    """
    Mallora C2 Interface.
    Advanced command line management system.
    """
    pass

@main.group()
def devices():
    """Manage device registry."""
    pass

@devices.command(name="list")
def list_devices():
    """List all registered devices."""
    devs = device_manager.list_devices()
    rows = [[dev_id, info.get('platform', 'unknown'), info.get('version', 'N/A')] for dev_id, info in devs.items()]
    print_table(["Device ID", "Platform", "Version"], rows)

@devices.command(name="add")
@click.argument("device_id")
@click.option("--platform", default="android")
@click.option("--version", default="unknown")
def add_device(device_id, platform, version):
    """Add a new device."""
    info = {"platform": platform, "version": version}
    device_manager.add_device(device_id, info)
    click.echo(f"Device {device_id} registered.")

@main.group()
def tasks():
    """Monitor background tasks."""
    pass

@tasks.command(name="list")
def list_tasks():
    """List all operational tasks."""
    tsks = command_processor.list_tasks()
    rows = [[tid, t['type'], t['module'], t['status']] for tid, t in tsks.items()]
    print_table(["Task ID", "Type", "Module", "Status"], rows)

@main.group()
def run():
    """Execute modules."""
    pass

@run.command(name="collect")
@click.argument("module")
@click.argument("device_id")
@click.option("--param", multiple=True)
def run_collection(module, device_id, param):
    """Collect data from device."""
    kwargs = dict(p.split('=', 1) for p in param if '=' in p)
    click.echo(f"Executing {module} on {device_id}...")
    result = command_processor.process_command(device_id, "collection", module, **kwargs)
    if result["status"] == "success":
        click.echo(json.dumps(result["data"], indent=2))
    else:
        click.echo(f"Error: {result['message']}")

@run.command(name="exploit")
@click.argument("module")
@click.argument("target")
def run_exploit(module, target):
    """Launch exploit against target."""
    click.echo(f"Launching {module} on {target}...")
    result = command_processor.process_command(target, "exploits", module, target=target)
    if result["status"] == "success":
        for stage in result["data"].get('stages', []):
            click.echo(f"  - {stage}")
        click.echo(f"Success. Session: {result['data'].get('session_id')}")
    else:
        click.echo(f"Error: {result['message']}")

@run.command(name="delivery")
@click.argument("module")
@click.argument("target")
def run_delivery(module, target):
    """Deliver payload to target."""
    click.echo(f"Delivering {module} to {target}...")
    result = command_processor.process_command(target, "delivery", module, target=target)
    if result["status"] == "success":
        click.echo(result["data"])
    else:
        click.echo(f"Error: {result['message']}")

if __name__ == "__main__":
    try:
        main()
    finally:
        command_processor.shutdown()
