# SISTEDIS API Documentation

## Overview

API untuk Sistem Deteksi Sampah Terdistribusi (SISTEDIS) dengan dukungan:

- Real-time polling data sensor (500ms)
- Kontrol mode auto/manual
- Kontrol servo manual
- Kalibrasi sensor warna

---

## 1. Ambil Data Realtime (Polling)

**Method:** `GET`  
**URL:** `/api/data`  
**Polling Interval:** 500ms (1000ms max)

### Response (JSON)

```json
{
  "mode": "manual",
  "is_calibrating": false,
  "gas_status": "OK",
  "gas_ppm": 50,
  "rgb_delta": {
    "r": 10,
    "g": 200,
    "b": 15
  },
  "detected_class": "organik",
  "current_servo_pos": "organik"
}
```

### Response Fields

| Field               | Type    | Description                                  |
| ------------------- | ------- | -------------------------------------------- |
| `mode`              | string  | "auto" atau "manual"                         |
| `is_calibrating`    | boolean | Proses kalibrasi sedang berjalan             |
| `gas_status`        | string  | "OK", "WARNING", atau "DANGER"               |
| `gas_ppm`           | int     | Pembacaan PPM gas sensor MQ-135              |
| `rgb_delta`         | object  | Selisih RGB dari background                  |
| `detected_class`    | string  | "organik", "anorganik", "b3", atau "unknown" |
| `current_servo_pos` | string  | Posisi servo saat ini                        |

### Gas Status Legend

- `OK`: < 100 ppm (normal)
- `WARNING`: 100-300 ppm (perhatian)
- `DANGER`: > 300 ppm (berbahaya)

---

## 2. Ganti Mode Auto/Manual

**Method:** `POST`  
**URL:** `/api/set_mode`  
**Content-Type:** `application/json`

### Request Body

```json
{
  "mode": "auto"
}
```

### Mode Options

- `"auto"` - Otomatis mendeteksi dan menggerakkan servo
- `"manual"` - Manual, tunggu perintah untuk menggerakkan servo

### Response

```json
{
  "status": "success",
  "mode": "auto"
}
```

---

## 3. Gerakkan Servo Manual

**Method:** `POST`  
**URL:** `/api/command`  
**Content-Type:** `application/json`

### Request Body

```json
{
  "type": "move",
  "val": "organik"
}
```

### Val Options

- `"organik"` - Posisi bak organik (hijau)
- `"anorganik"` - Posisi bak anorganik (kuning)
- `"b3"` - Posisi bak B3 (merah)

### Response

```json
{
  "status": "success",
  "message": "Servo moved to organik"
}
```

---

## 4. Reset Servo ke Tengah

**Method:** `POST`  
**URL:** `/api/command`  
**Content-Type:** `application/json`

### Request Body

```json
{
  "type": "reset"
}
```

### Response

```json
{
  "status": "success",
  "message": "Servo reset to center"
}
```

---

## 5. Kalibrasi Ulang Background (Sensor Warna)

**Method:** `POST`  
**URL:** `/api/command`  
**Content-Type:** `application/json`

### Request Body

```json
{
  "type": "recalibrate_bg"
}
```

**Gunakan ketika:**

- Cahaya di ruangan berubah drastis
- Hasil deteksi warna tidak akurat
- Pertama kali setup

### Response

```json
{
  "status": "success",
  "message": "Background calibration completed"
}
```

---

## JavaScript Examples

### Polling Real-time (Built-in)

```javascript
// Polling otomatis dimulai saat page load
// Setiap 500ms data di-fetch dari /api/data
// Frontend otomatis update UI
```

### Ganti Mode

```javascript
// Mode Auto
await fetch("/api/set_mode", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ mode: "auto" }),
});

// Mode Manual
await fetch("/api/set_mode", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ mode: "manual" }),
});
```

### Gerakkan Servo

```javascript
// Gerakkan ke Organik
await fetch("/api/command", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ type: "move", val: "organik" }),
});

// Gerakkan ke Anorganik
await fetch("/api/command", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ type: "move", val: "anorganik" }),
});

// Gerakkan ke B3
await fetch("/api/command", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ type: "move", val: "b3" }),
});
```

### Reset Servo

```javascript
await fetch("/api/command", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ type: "reset" }),
});
```

### Kalibrasi Warna

```javascript
await fetch("/api/command", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ type: "recalibrate_bg" }),
});
```

---

## Error Handling

Semua error response mengikuti format:

```json
{
  "status": "error",
  "message": "Error description"
}
```

### Common Errors

| Code | Message           | Solusi                                      |
| ---- | ----------------- | ------------------------------------------- |
| 400  | Invalid mode      | Mode harus "auto" atau "manual"             |
| 400  | Invalid val       | Val harus "organik", "anorganik", atau "b3" |
| 400  | Unknown command   | type tidak dikenali                         |
| 500  | Raspberry offline | Periksa koneksi ke Raspberry Pi             |

---

## Integration Notes

### Frontend (Web UI)

- Polling otomatis setiap 500ms
- Real-time update untuk semua sensors
- Responsive button controls
- Status badge untuk quick visual feedback

### Backend (Flask)

- Forward ke Raspberry Pi jika tersedia
- Cache local state jika Raspberry offline
- Log semua perintah untuk debugging

### Color Detection Logic

```
RGB Delta = |Current RGB - Background RGB|

- ORGANIK: G > R dan G > B (warna hijau dominan)
- ANORGANIK: Warna campuran (tidak ada dominan)
- B3: R > G dan R > B (warna merah dominan)
```

---

## Status Codes

| Code | Meaning                     |
| ---- | --------------------------- |
| 200  | Success                     |
| 400  | Bad Request (invalid input) |
| 500  | Server Error                |
| 503  | Raspberry Pi Offline        |

---

## Notes untuk Development

1. **Ganti dummy data** di `camera_detector.py` dengan pembacaan sensor ADC real
2. **Kalibrasi background** otomatis saat startup
3. **Gas threshold** dapat di-adjust di `camera_detector.py`
4. **Polling interval** dapat di-ubah di `app.js` (default 500ms)
5. **Servo angle mapping** di-handle oleh Raspberry Pi

---

**Last Updated:** 2026-01-09  
**Version:** 1.0.0
