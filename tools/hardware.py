import platform
import psutil
import shutil
import subprocess


def run_safe_command(command):
    """
    Runs only predefined, read-only Linux hardware commands.
    Arbitrary commands are never accepted.
    """

    allowed_commands = {
        "lscpu",
        "free",
        "lsblk",
        "lspci"
    }

    if command not in allowed_commands:
        return {
            "error": "Command is not allowed."
        }

    if platform.system() != "Linux":
        return {
            "error": "Linux command unavailable on this system."
        }

    if shutil.which(command) is None:
        return {
            "error": f"{command} is not installed."
        }

    try:
        result = subprocess.run(
            [command],
            capture_output=True,
            text=True,
            timeout=10,
            check=False
        )

        if result.returncode != 0:
            return {
                "error": result.stderr.strip() or "Command failed."
            }

        return {
            "output": result.stdout.strip()
        }

    except subprocess.TimeoutExpired:
        return {"error": "Command timed out."}


def get_cpu_info():
    """Collect CPU information."""

    return {
        "processor": platform.processor() or "Not available",
        "architecture": platform.machine(),
        "logical_cores": psutil.cpu_count(logical=True),
        "physical_cores": psutil.cpu_count(logical=False),
        "platform": platform.system()
    }


def get_memory_info():
    """Collect RAM information."""

    memory = psutil.virtual_memory()

    result = {
        "total_ram_gb": round(memory.total / (1024 ** 3), 2),
        "available_ram_gb": round(memory.available / (1024 ** 3), 2),
        "used_ram_percent": memory.percent
    }

    if platform.system() == "Linux":
        result["linux_memory_details"] = run_safe_command("free")

    return result


def get_disk_info():
    """Collect disk and storage information."""

    disks = []

    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)

            disks.append({
                "device": partition.device,
                "mountpoint": partition.mountpoint,
                "filesystem": partition.fstype,
                "total_gb": round(usage.total / (1024 ** 3), 2),
                "free_gb": round(usage.free / (1024 ** 3), 2)
            })

        except PermissionError:
            continue

    result = {"disks": disks}

    if platform.system() == "Linux":
        result["linux_disk_details"] = run_safe_command("lsblk")

    return result


def get_gpu_info():
    """Collect GPU information where available."""

    if platform.system() == "Linux":
        result = run_safe_command("lspci")

        if "output" in result:
            gpu_lines = [
                line for line in result["output"].splitlines()
                if "vga" in line.lower()
                or "3d controller" in line.lower()
                or "display controller" in line.lower()
            ]

            return {"gpu_devices": gpu_lines}

        return result

    return {
        "message": (
            "GPU inspection using Linux lspci is unavailable "
            "on this operating system."
        )
    }


def get_os_info():
    """Collect operating system information."""

    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine()
    }


# Fixed registry of available hardware tools.
HARDWARE_TOOLS = {
    "get_cpu_info": get_cpu_info,
    "get_memory_info": get_memory_info,
    "get_disk_info": get_disk_info,
    "get_gpu_info": get_gpu_info,
    "get_os_info": get_os_info
}
