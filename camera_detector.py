import json
BACKGROUND_RGB = {
    "r": 128,
    "g": 128,
    "b": 128
}

def calibrate_background(rgb_values):
    """
    Update background RGB ketika ada perubahan cahaya
    rgb_values: dict dengan keys 'r', 'g', 'b'
    """
    global BACKGROUND_RGB
    BACKGROUND_RGB = {
        "r": rgb_values.get("r", 128),
        "g": rgb_values.get("g", 128),
        "b": rgb_values.get("b", 128)
    }
    print(f"✓ Background calibrated: R={BACKGROUND_RGB['r']}, G={BACKGROUND_RGB['g']}, B={BACKGROUND_RGB['b']}")

def get_rgb_delta(current_rgb):
    """
    Hitung delta/selisih dari background
    Ini untuk akurasi deteksi yang lebih baik
    """
    delta = {
        "r": abs(current_rgb.get("r", 0) - BACKGROUND_RGB["r"]),
        "g": abs(current_rgb.get("g", 0) - BACKGROUND_RGB["g"]),
        "b": abs(current_rgb.get("b", 0) - BACKGROUND_RGB["b"])
    }
    return delta

def classify_by_color(rgb_delta):
    """
    Klasifikasi sampah berdasarkan RGB delta
    
    Rules:
    - ORGANIK (hijau dominan): G > R dan G > B
    - ANORGANIK (warna lain): R > G + B atau B > G + R
    - B3 (merah dominan): R > G dan R > B (dan nilai tinggi)
    """
    r = rgb_delta.get("r", 0)
    g = rgb_delta.get("g", 0)
    b = rgb_delta.get("b", 0)
    
    total = r + g + b
    if total < 50:
        return "unknown", 0.0
    
    max_val = max(r, g, b)
    confidence = min(max_val / total, 1.0)
    
    if g > r and g > b and g > 80:
        return "organik", confidence
    elif r > g and r > b and r > 100:
        return "b3", confidence
    else:
        return "anorganik", confidence

def check_gas_status(ppm):
    """
    Tentukan status gas berdasarkan PPM
    
    Normal: < 100 ppm
    Warning: 100-300 ppm
    Danger: > 300 ppm
    """
    if ppm < 100:
        return "OK"
    elif ppm < 300:
        return "WARNING"
    else:
        return "DANGER"

def run_detection_once(rgb_reading=None, gas_ppm=None):
    """
    Jalankan 1 kali deteksi.
    
    Args:
        rgb_reading: dict dengan keys 'r', 'g', 'b' (opsional, untuk testing)
        gas_ppm: int PPM gas sensor (opsional)
    
    Return:
        label (str), confidence (float)
    """
    
    # ==========================================
    # TODO: Ganti dengan pembacaan sensor real
    # ==========================================
    
    if rgb_reading is None:
        rgb_reading = {
            "r": 150,  
            "g": 220,  
            "b": 100   
        }
    
    rgb_delta = get_rgb_delta(rgb_reading)
    
    detected_class, confidence = classify_by_color(rgb_delta)
    
    print(f"📊 Detection: {detected_class.upper()} (confidence: {confidence:.2f})")
    print(f"   Raw RGB: R={rgb_reading['r']} G={rgb_reading['g']} B={rgb_reading['b']}")
    print(f"   Delta: R={rgb_delta['r']} G={rgb_delta['g']} B={rgb_delta['b']}")
    
    return detected_class, confidence

def run_camera_detection():
    """Alias untuk run_detection_once"""
    return run_detection_once()
