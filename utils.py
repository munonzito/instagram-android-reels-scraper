import json
import os
import time
from datetime import datetime
from typing import Optional

import uiautomator2 as u2


def get_connected_device() -> u2.Device:
    """Connect to the first available USB-connected Android device."""
    try:
        device = u2.connect()
        device_info = device.info
        print(f"Connected to device: {device_info.get('productName', 'Unknown')}")
        print(f"Screen size: {device.window_size()}")
        return device
    except Exception as e:
        raise ConnectionError(f"Failed to connect to device. Make sure USB debugging is enabled and device is connected. Error: {e}")


def ensure_instagram_open(device: u2.Device, package: str = "com.instagram.android") -> bool:
    """Ensure Instagram is open, start it if not."""
    current_app = device.app_current()
    if current_app.get("package") == package:
        print("Instagram is already open")
        return True
    
    print("Starting Instagram...")
    device.app_start(package)
    device.wait_activity(f"{package}.*", timeout=5)
    return True


def get_clipboard_content(device: u2.Device) -> Optional[str]:
    """Get the current clipboard content from the device."""
    import re
    
    # Try service call clipboard - parse the ASCII portion of the hex dump
    try:
        result = device.shell("service call clipboard 2 i32 1 i32 1")
        output = result.output if result.output else ""
        
        # Extract the ASCII portion from the right side of the hex dump
        # Each line looks like: 0x00000000: xxxxxxxx xxxxxxxx ... 'ASCII...'
        ascii_parts = re.findall(r"'([^']+)'", output)
        ascii_text = "".join(ascii_parts)
        
        # Clean up - remove dots used for non-printable chars and extra spaces
        ascii_text = ascii_text.replace(".", "")
        
        # Look for Instagram URL pattern
        if "instagram" in ascii_text.lower():
            # Try to extract URL - it might be fragmented
            # Look for the reel ID pattern
            reel_match = re.search(r'reel/([A-Za-z0-9_-]+)', ascii_text)
            if reel_match:
                reel_id = reel_match.group(1)
                return f"https://www.instagram.com/reel/{reel_id}/"
        
    except Exception:
        pass
    
    return None


def set_clipboard_content(device: u2.Device, text: str) -> bool:
    """Set clipboard content on the device."""
    try:
        device.shell(f"am broadcast -a clipper.set -e text '{text}'")
        return True
    except Exception:
        return False


def save_reels_to_json(reels: list, output_path: str, session_start: datetime) -> None:
    """Save collected reels to a JSON file."""
    data = {
        "session": session_start.isoformat(),
        "total_count": len(reels),
        "reels": reels
    }
    
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Saved {len(reels)} reels to {output_path}")


def load_existing_reels(output_path: str) -> list:
    """Load existing reels from a JSON file if it exists."""
    if os.path.exists(output_path):
        with open(output_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("reels", [])
    return []


def log(message: str, verbose: bool = True) -> None:
    """Print a log message with timestamp."""
    if verbose:
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
