# SISTEDIS - Sistem Deteksi Sampah Terdistribusi

Platform web untuk sistem pengklasifikasian sampah otomatis menggunakan sensor warna (RGB) dan sensor gas (MQ-135).

## Features

✅ **Real-time Sensor Polling** (500ms interval)  
✅ **Automatic Waste Classification** (Organik, Anorganik, B3)  
✅ **Auto/Manual Mode Control**  
✅ **Servo Motor Control**  
✅ **Color Sensor Calibration**  
✅ **Gas Sensor Monitoring**  
✅ **Data Logging & History**  
✅ **Responsive Web UI**

## Technology Stack

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Database**: SQLite3
- **Communication**: HTTP REST API, JSON

## Project Structure

```
sistedis_web/
├── app.py                  # Main Flask application & API endpoints
├── camera_detector.py      # Sensor & classification logic
├── database.py             # Database operations
├── requirements.txt        # Python dependencies
├── API.md                  # API Documentation
├── README.md              # This file
├── static/
│   ├── app.js             # Frontend JavaScript (polling, controls)
│   └── style.css          # Frontend styling
└── templates/
    └── index.html         # Frontend HTML
```

## Installation

### Prerequisites

- Python 3.7+
- pip
- Raspberry Pi (for actual sensor hardware) - optional for testing

### Setup

1. **Clone/Download the project**

```bash
cd c:\xampp\htdocs\sistedis_web
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Initialize database** (optional, auto-init on first run)

```bash
python -c "from database import init_db; init_db()"
```

4. **Run the application**

```bash
python app.py
```

5. **Access the web UI**
   Open browser: `http://localhost:5000`

## Quick Start

### 1. Web Interface

- **Open** `http://localhost:5000` di browser
- **Monitor** sensor real-time (gas PPM, RGB values)
- **Click buttons** untuk kontrol servo dan mode

### 2. API Endpoints

#### Get Real-time Data (Polling)

```bash
curl http://localhost:5000/api/data
```

#### Set Mode Auto

```bash
curl -X POST http://localhost:5000/api/set_mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"auto"}'
```

#### Move Servo to Organik

```bash
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"type":"move","val":"organik"}'
```

#### Calibrate Color Sensor

```bash
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"type":"recalibrate_bg"}'
```

Lihat [API.md](API.md) untuk dokumentasi API lengkap.

## How It Works

### Color Detection Logic

```
Sensor membaca RGB → Bandingkan dengan Background
                  → Hitung Delta (selisih)
                  → Klasifikasi berdasarkan dominasi warna:

- ORGANIK (Hijau)    : G > R dan G > B
- ANORGANIK (Campuran): Warna tidak dominan
- B3 (Merah)         : R > G dan R > B
```

### Gas Sensor Status

```
PPM Reading → Kategorisasi:

< 100 ppm    → OK (Hijau)
100-300 ppm  → WARNING (Kuning)
> 300 ppm    → DANGER (Merah)
```

### Operation Modes

#### Manual Mode

- User klik tombol untuk gerakkan servo
- Sistem tunggu input sebelum bergerak

#### Auto Mode

- Sistem otomatis detect warna
- Otomatis gerakkan servo ke posisi yang sesuai
- Real-time monitoring tanpa intervensi

## Configuration

### Backend (app.py)

- `RASPBERRY_API`: URL Raspberry Pi API (default: `http://192.168.100.142:5000`)

### Frontend (app.js)

- Polling interval: 500ms (dapat diubah)
- Status badge colors: Customizable di CSS

### Sensor (camera_detector.py)

- Background RGB: Dikalibrasi saat startup
- Gas threshold: Dapat di-adjust
- Color classification rules: Di-set di `classify_by_color()`

## Sensor Integration

### RGB Color Sensor

Sensor TCS34725 atau sejenis:

- Pin A0 → Red channel
- Pin A1 → Green channel
- Pin A2 → Blue channel

Baca raw RGB di Raspberry Pi, kirim ke server via `/api/data`

### Gas Sensor (MQ-135)

- Pin ADC → Analog input
- Convert to PPM value
- Kirim ke server via `/api/data`

### Servo Motor

- Standard 180° servo
- Positions: Organik (0°), Anorganik (90°), B3 (180°)
- PWM control via Raspberry Pi GPIO

## Troubleshooting

### Raspberry Pi Offline

- Check koneksi network
- Verify URL di `app.py` (RASPBERRY_API)
- Frontend akan display "OFFLINE" di gas status

### Color Detection Inaccurate

- Click "🔄 Kalibrasi Warna" button
- Pastikan cahaya stabil di sekitar sensor
- Check background RGB values di database

### Servo Not Moving

- Verify koneksi servo ke Raspberry Pi
- Check PWM pin configuration
- Test dengan manual curl command

### Database Errors

- Delete `sistedis.db` untuk reset
- Run `python -c "from database import init_db; init_db()"`

## Development Notes

### Adding New Endpoints

1. Add function di `app.py` dengan `@app.route()`
2. Handle request/response dengan JSON
3. Log ke database jika diperlukan
4. Update `API.md` documentation

### Modifying Classification Logic

1. Edit `classify_by_color()` di `camera_detector.py`
2. Adjust RGB threshold values
3. Test dengan berbagai sampel warna
4. Log results untuk analyze pattern

### Sensor Calibration

1. Auto-calibrate background saat startup
2. Manual recalibrate via `/api/command` endpoint
3. Store calibration history di database
4. Compare multiple calibrations untuk akurasi

## Database Schema

### sensor_data

- Stores raw RGB readings dan gas PPM
- Indexed by timestamp
- Auto-cleanup setelah 30 hari (optional)

### detection_data

- Logs setiap classification result
- Includes confidence score
- Untuk analytics dan training data

### servo_commands

- Audit trail untuk semua servo movements
- Track mode saat command dijalankan

### calibration_history

- Background RGB setiap kali kalibrasi
- Untuk troubleshoot color detection issues

## Performance Optimization

- **Frontend**: Polling 500ms (tidak lebih sering)
- **Backend**: Async forwarding ke Raspberry Pi
- **Database**: Indexed timestamps untuk query cepat
- **Network**: Compression disabled (small payloads)

## Security Notes

- ⚠️ Debug mode aktif (dapat dimatikan di production)
- ⚠️ No authentication (add jika public facing)
- ⚠️ CORS enabled untuk semua origin
- ⚠️ Input validation minimum

## Future Enhancements

- [ ] WebSocket untuk real-time updates (replace polling)
- [ ] Graph/Chart untuk sensor trends
- [ ] Multi-user support dengan login
- [ ] Mobile app
- [ ] Machine Learning model untuk accuracy improvement
- [ ] Email/SMS alerts untuk errors
- [ ] Cloud backup untuk data logging
- [ ] Advanced analytics dashboard

## License

MIT License

## Support

Untuk issues, pertanyaan, atau suggestions:

1. Check existing documentation
2. Review code comments
3. Test dengan dummy data
4. Contact system administrator

---

**Version**: 1.0.0  
**Last Updated**: 2026-01-09  
**Status**: Active Development
