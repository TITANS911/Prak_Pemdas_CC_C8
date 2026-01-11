# SISTEDIS Configuration Guide

File ini menjelaskan semua setting yang dapat dikustomisasi.

## Backend Configuration (app.py)

### Raspberry Pi Connection

```python
RASPBERRY_API = "http://192.168.100.142:5000"
```

- **Default**: `http://192.168.100.142:5000`
- **Change if**: IP address Raspberry Pi berubah
- **Effect**: Server akan forward sensor requests ke URL ini

### Flask Debug Mode

```python
app.run(debug=True, host="0.0.0.0", port=5000)
```

- **debug=True**: Reload otomatis saat file berubah (development only)
- **host="0.0.0.0"**: Accessible dari semua IP addresses
- **port=5000**: Server berjalan di port 5000

**Untuk production**:

```python
app.run(debug=False, host="127.0.0.1", port=5000)
```

## Sensor Configuration (camera_detector.py)

### Background RGB Calibration

```python
BACKGROUND_RGB = {
    "r": 128,
    "g": 128,
    "b": 128
}
```

- Auto-calibrate saat startup
- Manual calibration via `/api/command` endpoint
- Affects accuracy dari color detection

### Color Classification Thresholds

#### Organik (Green)

```python
if g > r and g > b and g > 80:
    return "organik"
```

- Threshold G channel: `> 80`
- Change jika organik tidak terdeteksi
- Increase threshold jika false positives

#### B3 (Red)

```python
elif r > g and r > b and r > 100:
    return "b3"
```

- Threshold R channel: `> 100`
- Higher threshold = more sensitive
- Tuning untuk red detection

#### Anorganik (Other)

```python
else:
    return "anorganik"
```

- Default classification untuk warna lain
- Fallback jika tidak ada dominan clear

### Gas Status Thresholds

```python
if ppm < 100:
    return "OK"
elif ppm < 300:
    return "WARNING"
else:
    return "DANGER"
```

- OK: `< 100 ppm`
- WARNING: `100-300 ppm`
- DANGER: `> 300 ppm`

**Adjust if**:

- Sensor value sering WARNING padahal aman
- Atau sebaliknya, tidak warning saat berbau

### Confidence Calculation

```python
confidence = min(max_val / total, 1.0)
```

- Semakin dominan warna semakin tinggi confidence
- Range: 0.0 - 1.0
- Gunakan untuk filter false positives

## Frontend Configuration (app.js)

### Polling Interval

```javascript
pollInterval = setInterval(updateData, 500); // 500ms
```

- **Default**: 500ms
- **Range**: 300ms - 2000ms
- **Too fast**: Beban ke server, CPU usage tinggi
- **Too slow**: Data terasa laggy, responsiveness kurang

**Change**:

```javascript
pollInterval = setInterval(updateData, 1000); // 1 second
```

### Gas Bar Maximum Value

```javascript
let gasPercent = Math.min((gasPPM / 300) * 100, 100);
```

- Max PPM untuk bar visualization: `300`
- Change untuk adjust visual scale
- Contoh, jika max PPM 500:

```javascript
let gasPercent = Math.min((gasPPM / 500) * 100, 100);
```

### Color Bar Calculation

```javascript
let colorPercent = Math.min(((r + g + b) / 600) * 100, 100);
```

- Sum RGB max value: `600`
- Change untuk adjust bar sensitivity
- Default: 255 + 255 + 255 = 765, capped at 600

## Database Configuration (database.py)

### Database File

```python
DB_NAME = "sistedis.db"
```

- Default location: Project root
- Change untuk custom path:

```python
DB_NAME = "/var/lib/sistedis/sistedis.db"
```

### Data Retention (Future Feature)

```python
# TODO: Auto cleanup setelah X hari
DAYS_RETENTION = 30
```

- Planned untuk auto-delete old data
- Mencegah database terlalu besar

### Logging Level

```python
# TODO: Add logging configuration
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Web UI Customization (style.css)

### Color Scheme

#### Dark Mode (Current)

```css
background: linear-gradient(135deg, #0b1220, #040711);
```

- Background color
- Change untuk custom theme

#### Primary Colors

```css
.badge.green {
  background: #10b981;
} /* Organik */
.badge.red {
  background: #ef4444;
} /* Danger */
.badge.blue {
  background: #3b82f6;
} /* Manual */
.badge.purple {
  background: #a855f7;
} /* Auto */
```

Change untuk different color scheme:

```css
.badge.green {
  background: #00cc00;
} /* Bright green */
```

#### Button Gradient

```css
.btn {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
}
```

### Responsive Layout

```css
grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
```

- Min card width: `280px`
- Cards adjust otomatis
- Change untuk larger/smaller cards

### Font & Typography

```css
font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen,
  Ubuntu, sans-serif;
font-size: 14px;
font-weight: 600;
```

### Animation Speed

```css
transition: width 0.3s ease; /* Bar animation */
transition: all 0.3s ease; /* Button hover */
```

## API Response Format Configuration

### Add Custom Fields

Edit di `app.py` `/api/data` endpoint:

```python
return jsonify({
    "mode": APP_STATE["mode"],
    "is_calibrating": APP_STATE["is_calibrating"],
    # Add custom fields:
    "timestamp": datetime.now().isoformat(),
    "servo_voltage": read_servo_voltage(),  # Example
})
```

### Change Response Field Names

Di `app.js` `updateData()` function:

```javascript
// Dari:
const gasPPM = data.gas_ppm || 0;

// Menjadi:
const gasPPM = data.gas_value || 0; // Match dengan response field name
```

## Environment Variables (Future Enhancement)

Planned untuk production setup:

```python
# .env file
RASPBERRY_API=http://192.168.100.142:5000
FLASK_ENV=production
FLASK_DEBUG=False
DATABASE_PATH=/var/lib/sistedis/sistedis.db
LOG_LEVEL=INFO
```

## Hardware Sensor Calibration

### RGB Sensor Calibration

1. Place white object di sensor
2. Click "🔄 Kalibrasi Warna" button
3. System stores background RGB
4. Database logs calibration event

### Gas Sensor Calibration

1. Run sensor di clean air
2. Record baseline PPM value
3. Adjust threshold jika needed
4. Test dengan different gases

## Performance Tuning

### For Slow Systems

```python
# Reduce polling frequency
pollInterval = setInterval(updateData, 2000);  # 2 seconds

# Reduce database queries
c.execute("SELECT * FROM sensor_data LIMIT 10")  # Limit results
```

### For High-Traffic

```python
# Enable caching
from functools import lru_cache

@lru_cache(maxsize=128)
def get_sensor_data():
    ...
```

### For Network Latency

```python
# Increase timeout
r = requests.get(RASPBERRY_API, timeout=5)  # 5 seconds
```

## Debugging Configuration

### Flask Debug Toolbar

```python
from flask_debugtoolbar import DebugToolbarExtension
toolbar = DebugToolbarExtension(app)
```

### Console Logging

```python
# Di app.py
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug("Sensor data received")
logger.warning("Servo timeout")
logger.error("Database error")
```

### Browser Console Logging

```javascript
// Di app.js
console.log("✓ Data updated");
console.warn("⚠️ Slow response");
console.error("✗ API error");
```

## Checklist Sebelum Production

- [ ] Change `RASPBERRY_API` ke IP actual Raspberry Pi
- [ ] Set `debug=False` di Flask
- [ ] Change `host="127.0.0.1"` untuk local only
- [ ] Add authentication jika public facing
- [ ] Setup HTTPS/SSL certificate
- [ ] Configure CORS properly
- [ ] Implement rate limiting
- [ ] Setup database backup
- [ ] Configure logging to file
- [ ] Test semua sensors
- [ ] Calibrate color dan gas sensors
- [ ] Document custom configurations
- [ ] Setup monitoring/alerting

---

**Last Updated**: 2026-01-09  
**Version**: 1.0.0
