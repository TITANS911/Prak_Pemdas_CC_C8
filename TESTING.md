# SISTEDIS Testing & Validation Guide

## Quick Test dengan cURL

### 1. Test Get Data (Polling)

```bash
curl http://localhost:5000/api/data
```

**Expected Response:**

```json
{
  "mode": "manual",
  "is_calibrating": false,
  "gas_status": "OK",
  "gas_ppm": 0,
  "rgb_delta": { "r": 0, "g": 0, "b": 0 },
  "detected_class": "unknown",
  "current_servo_pos": "organik"
}
```

### 2. Test Set Mode Auto

```bash
curl -X POST http://localhost:5000/api/set_mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"auto"}'
```

**Expected Response:**

```json
{
  "status": "success",
  "mode": "auto"
}
```

### 3. Test Set Mode Manual

```bash
curl -X POST http://localhost:5000/api/set_mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"manual"}'
```

### 4. Test Move Servo - Organik

```bash
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"type":"move","val":"organik"}'
```

### 5. Test Move Servo - Anorganik

```bash
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"type":"move","val":"anorganik"}'
```

### 6. Test Move Servo - B3

```bash
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"type":"move","val":"b3"}'
```

### 7. Test Reset Servo

```bash
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"type":"reset"}'
```

### 8. Test Calibrate Background

```bash
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"type":"recalibrate_bg"}'
```

## JavaScript Testing di Browser Console

Open browser console (F12) dan jalankan:

### Get Data

```javascript
fetch("/api/data")
  .then((r) => r.json())
  .then((data) => console.log(data));
```

### Set Mode Auto

```javascript
fetch("/api/set_mode", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ mode: "auto" }),
})
  .then((r) => r.json())
  .then((d) => console.log(d));
```

### Move Servo

```javascript
fetch("/api/command", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ type: "move", val: "organik" }),
})
  .then((r) => r.json())
  .then((d) => console.log(d));
```

## Manual Testing Checklist

### UI Components

- [ ] Mode display shows "MANUAL" on startup
- [ ] Gas PPM shows "0" dan status "OFFLINE"
- [ ] RGB values show "R:0 G:0 B:0"
- [ ] Detected class shows "-"
- [ ] Servo position shows "ORGANIK"

### Polling/Real-time

- [ ] Data updates setiap 500ms (watch Network tab)
- [ ] No console errors saat polling
- [ ] Memory tidak leak (check task manager)

### Mode Control

- [ ] Click "🎮 Manual" button → mode berubah ke MANUAL
- [ ] Click "🤖 Auto" button → mode berubah ke AUTO
- [ ] Mode display update correctly

### Servo Control

- [ ] Click "🥬 Organik" → current servo shows ORGANIK
- [ ] Click "♻️ Anorganik" → current servo shows ANORGANIK
- [ ] Click "⚠️ B3" → current servo shows B3
- [ ] Click "🔙 Reset ke Tengah" → servo shows ORGANIK

### Calibration

- [ ] Click "🔄 Kalibrasi Warna" → status shows KALIBRASI... then SIAP
- [ ] No errors di console

### Error Handling

- [ ] Disconnect Raspberry Pi → gas status shows OFFLINE
- [ ] Invalid API request → error di console (not page crash)
- [ ] Slow network → UI still responsive (no freeze)

## Performance Testing

### Browser DevTools Network Tab

1. Open DevTools (F12)
2. Go to Network tab
3. Refresh page
4. Check:
   - [ ] app.js: < 10KB
   - [ ] style.css: < 5KB
   - [ ] /api/data: < 1KB response
   - [ ] No failed requests

### Browser DevTools Performance Tab

1. Open DevTools (F12)
2. Go to Performance tab
3. Record 10 seconds
4. Check:
   - [ ] FPS > 30
   - [ ] No long tasks (> 50ms)
   - [ ] Memory stable (tidak naik terus)

### Server Side

```bash
# Check CPU usage
# Python app.py harus < 5% CPU idle

# Check memory
# Flask server harus < 100MB

# Check response time
curl -w "Response time: %{time_total}s\n" http://localhost:5000/api/data
```

## Data Persistence Testing

### Database

```bash
# Check if database created
ls -la sistedis.db

# Query sensor history
sqlite3 sistedis.db "SELECT * FROM sensor_data LIMIT 5"
```

### Log Entries

```bash
# Check Flask logs di terminal
# Should see: "GET /api/data", "POST /api/command", etc
```

## Integration Testing

### With Dummy Sensor Data

Di `camera_detector.py`, update dummy data:

```python
if rgb_reading is None:
    rgb_reading = {
        "r": 50,   # Green strong
        "g": 200,
        "b": 30
    }

detected_class, confidence = classify_by_color(get_rgb_delta(rgb_reading))
print(f"Result: {detected_class}")  # Should print "organik"
```

### Expected Classifications

```
Green strong (R:50, G:200, B:30)      → ORGANIK
Red strong (R:200, G:50, B:30)        → B3
Mixed (R:150, G:150, B:150)           → ANORGANIK
Very dim (R:10, G:10, B:10)           → UNKNOWN
```

## Edge Cases to Test

### Low Light

- RGB values semua < 30
- Should return "unknown"

### High Confidence

- One color strongly dominates
- Confidence should be > 0.8

### Gas Threshold

- < 100 ppm → OK
- 100-300 ppm → WARNING
- > 300 ppm → DANGER

### Servo Limits

- Invalid move value → Error message
- Reset always works
- Multiple moves in sequence

## Browser Compatibility

Test di berbagai browser:

- [ ] Chrome/Chromium
- [ ] Firefox
- [ ] Safari
- [ ] Edge
- [ ] Mobile (Chrome Android, Safari iOS)

## Responsive Design

- [ ] Desktop (1920x1080)
- [ ] Tablet (768x1024)
- [ ] Mobile (375x812)

Test dengan:

```
DevTools → Ctrl+Shift+M → Select device
```

---

**Last Updated**: 2026-01-09  
**Status**: Ready for Testing
