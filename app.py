from flask import Flask, jsonify, render_template, request
import requests
from camera_detector import run_detection_once, check_gas_status
import time

app = Flask(__name__)

# Global state
APP_STATE = {
    "mode": "manual",
    "is_calibrating": False,
    "current_servo_pos": "organik",
    "bg_calibrated": False
}

# Raspberry Pi API
RASPBERRY_API = "http://192.168.100.142:5000"

def get_sensor_data():
    """Ambil data sensor dari Raspberry Pi"""
    try:
        r = requests.get(f"{RASPBERRY_API}/api/data", timeout=2)
        print(f"[DEBUG] From Raspberry: {r.json()}")
        return r.json()
    except Exception as e:
        print(f"[DEBUG] Raspberry error, using dummy data: {e}")
        # TEST: PPM = 250 seharusnya tampil "BAU" DANGER status
        return {
            "gas_status": "OK",
            "gas_ppm": 250,
            "rgb_delta": {"r": 100, "g": 100, "b": 100},
            "detected_class": "anorganik"  # Bukan organik untuk jelas bedanya
        }

def forward_command_to_raspberry(command):
    """Kirim perintah ke Raspberry Pi"""
    try:
        r = requests.post(f"{RASPBERRY_API}/api/command", json=command, timeout=2)
        return r.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}

def forward_mode_to_raspberry(mode_data):
    """Kirim mode ke Raspberry Pi"""
    try:
        r = requests.post(f"{RASPBERRY_API}/api/set_mode", json=mode_data, timeout=2)
        return r.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/data", methods=["GET"])
def get_data():
    """Ambil data realtime (polling)"""
    sensor_data = get_sensor_data()
    
    # Auto-detect class jika mode adalah auto
    detected_class = sensor_data.get("detected_class", "unknown")
    if APP_STATE["mode"] == "auto":
        detected_class, _ = run_detection_once()
    
    # Generate gas_status dan gas_ppm
    gas_ppm = sensor_data.get("gas_ppm", 0)
    gas_status_from_pi = sensor_data.get("gas_status", "OFFLINE")
    
    # Map status dari Raspberry: BERSIH -> OK, BAU -> WARNING
    if gas_status_from_pi == "BERSIH":
        gas_status = "OK"
        if gas_ppm == 0:
            gas_ppm = 50  # Default bersih PPM
    elif gas_status_from_pi == "BAU":
        gas_status = "WARNING"
        if gas_ppm == 0:
            gas_ppm = 150  # Default bau PPM
    else:
        gas_status = check_gas_status(gas_ppm) if gas_ppm > 0 else "OFFLINE"
    
    print(f"[DEBUG] From Pi: {gas_status_from_pi}, Mapped: {gas_status}, PPM: {gas_ppm}")
    
    return jsonify({
        "mode": APP_STATE["mode"],
        "is_calibrating": APP_STATE["is_calibrating"],
        "gas_status": gas_status,
        "gas_ppm": gas_ppm,
        "rgb_delta": sensor_data.get("rgb_delta", {"r": 0, "g": 0, "b": 0}),
        "detected_class": detected_class,
        "current_servo_pos": APP_STATE["current_servo_pos"]
    })

@app.route("/api/set_mode", methods=["POST"])
def set_mode():
    """Ganti mode auto/manual"""
    data = request.json
    mode = data.get("mode", "manual")
    
    if mode not in ["auto", "manual"]:
        return jsonify({"status": "error", "message": "Invalid mode"}), 400
    
    APP_STATE["mode"] = mode
    
    # Forward ke Raspberry Pi
    forward_mode_to_raspberry({"mode": mode})
    
    return jsonify({
        "status": "success",
        "mode": APP_STATE["mode"]
    })

@app.route("/api/command", methods=["POST"])
def execute_command():
    """Eksekusi perintah: move, reset, recalibrate_bg"""
    data = request.json
    command_type = data.get("type")
    
    if command_type == "move":
        val = data.get("val")
        if val not in ["organik", "anorganik", "b3"]:
            return jsonify({"status": "error", "message": "Invalid val"}), 400
        
        APP_STATE["current_servo_pos"] = val
        result = forward_command_to_raspberry({"type": "move", "val": val})
        return jsonify(result)
    
    elif command_type == "reset":
        APP_STATE["current_servo_pos"] = "organik"
        result = forward_command_to_raspberry({"type": "reset"})
        return jsonify(result)
    
    elif command_type == "recalibrate_bg":
        APP_STATE["is_calibrating"] = True
        result = forward_command_to_raspberry({"type": "recalibrate_bg"})
        APP_STATE["is_calibrating"] = False
        APP_STATE["bg_calibrated"] = True
        return jsonify(result)
    
    else:
        return jsonify({"status": "error", "message": "Unknown command"}), 400

@app.route("/sync")
def sync_data():
    """Legacy endpoint - gunakan /api/data"""
    return get_data()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
