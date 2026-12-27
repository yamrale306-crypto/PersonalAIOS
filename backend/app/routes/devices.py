"""Personal AI OS - Device Routes"""

from fastapi import APIRouter, HTTPException
from app.config import settings
from app.database import fetch_one, execute

router = APIRouter(tags=["devices"])


@router.get("/oppo")
async def oppo_status():
    """Get OPPO Android device status via ADB."""
    import subprocess
    
    try:
        # Check ADB device
        result = subprocess.run(
            ["adb", "devices"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        
        # Get model property
        model_result = subprocess.run(
            ["adb", "shell", "getprop", "ro.product.model"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        
        # Get Android version
        sdk_result = subprocess.run(
            ["adb", "shell", "getprop", "ro.build.version.sdk"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        
        # Get screen size
        size_result = subprocess.run(
            ["adb", "shell", "wm", "size"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        
        return {
            "connected": "device" in result.stdout,
            "model": model_result.stdout.strip() if model_result.stdout else None,
            "android_version": sdk_result.stdout.strip() if sdk_result.stdout else None,
            "sdk_level": int(sdk_result.stdout.strip()) if sdk_result.stdout and sdk_result.stdout.strip().isdigit() else 22,
            "screen_size": size_result.stdout.strip() if size_result.stdout else None,
            "transport": "usb",
        }
    except Exception as e:
        return {
            "connected": False,
            "error": str(e),
            "transport": "usb",
        }


@router.get("/esp32")
async def esp32_status():
    """Get ESP32 serial status."""
    import serial
    import json
    
    port = settings.esp32_port
    baudrate = settings.esp32_baudrate
    
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        
        # Try sending heartbeat
        ser.write(b'{"type": "heartbeat"}\n')
        import time
        time.sleep(0.5)
        
        if ser.in_waiting:
            response = ser.read(ser.in_waiting).decode("utf-8", errors="replace").strip()
        else:
            response = ""
        
        ser.close()
        
        return {
            "port": port,
            "baudrate": baudrate,
            "connected": True,
            "heartbeat": response if response else "no response",
            "status": "online" if response else "offline",
        }
    except serial.SerialException as e:
        return {
            "port": port,
            "baudrate": baudrate,
            "connected": False,
            "error": f"Serial port error: {str(e)}",
            "status": "disconnected",
        }
    except Exception as e:
        return {
            "port": port,
            "baudrate": baudrate,
            "connected": False,
            "error": f"Unexpected error: {str(e)}",
            "status": "error",
        }


@router.post("/esp32/send")
async def esp32_send_command(command: dict):
    """Send a command to the ESP32."""
    import serial
    import json
    
    port = settings.esp32_port
    baudrate = settings.esp32_baudrate
    
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        
        # Send command as JSON
        ser.write(json.dumps(command).encode("utf-8") + b"\n")
        import time
        time.sleep(0.5)
        
        if ser.in_waiting:
            response = ser.read(ser.in_waiting).decode("utf-8", errors="replace").strip()
        else:
            response = "no response"
        
        ser.close()
        
        return {
            "sent": command,
            "response": response,
            "status": "sent",
        }
    except serial.SerialException as e:
        return {
            "error": f"Serial port error: {str(e)}",
            "status": "port_error",
        }
    except Exception as e:
        return {
            "error": f"Unexpected error: {str(e)}",
            "status": "error",
        }