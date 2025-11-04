# Thai Astrology Chart Calculator

โปรแกรมคำนวณและแสดงผลแผนภูมิโหราศาสตร์ไทยโดยใช้ Swiss Ephemeris

## ไฟล์ในโปรเจกต์

### 1. `calculate_planets_python.py`
สคริปต์ Python สำหรับคำนวณตำแหน่งดาวเคราะห์แบบ standalone

**การใช้งาน:**
```bash
# ติดตั้ง dependencies
pip install pyswisseph

# รันโปรแกรม
python3 calculate_planets_python.py
```

**คุณสมบัติ:**
- คำนวณตำแหน่งดาวเคราะห์ 9 ดวง (อาทิตย์, จันทร์, พุธ, ศุกร์, อังคาร, พฤหัส, เสาร์, ราหู, เกตุ)
- คำนวณลัคนา (Ascendant) และบ้าน 12 หลัง
- แปลงองศาเป็นราศีและองศาในราศี
- Export ข้อมูลเป็น JSON

### 2. `api_server.py`
FastAPI server สำหรับให้บริการ API คำนวณตำแหน่งดาวเคราะห์

**การใช้งาน:**
```bash
# ติดตั้ง dependencies
pip install fastapi uvicorn pyswisseph

# รันเซิร์ฟเวอร์
python3 api_server.py

# หรือ
uvicorn api_server:app --reload --host 0.0.0.0 --port 8000
```

**API Endpoints:**
- `GET /` - หน้าแรก
- `POST /api/calculate` - คำนวณตำแหน่งดาวเคราะห์
- `GET /api/test` - ทดสอบด้วยข้อมูลตัวอย่าง
- `GET /docs` - API Documentation (Swagger UI)
- `GET /redoc` - Alternative API Documentation

**ตัวอย่างการเรียก API:**
```bash
curl -X POST "http://localhost:8000/api/calculate" \
  -H "Content-Type: application/json" \
  -d '{
    "year": 2025,
    "month": 10,
    "day": 25,
    "hour": 19,
    "minute": 0,
    "second": 0,
    "latitude": 13.7563,
    "longitude": 100.5018,
    "timezone_offset": 7
  }'
```

### 3. `thai_astrology_chart.html`
HTML/JavaScript สำหรับแสดงผลแผนภูมิด้วย D3.js (ใช้ข้อมูลตัวอย่าง)

**การใช้งาน:**
- เปิดไฟล์ด้วยเว็บเบราว์เซอร์
- แผนภูมิจะแสดงทันทีพร้อมข้อมูลตัวอย่าง

### 4. `thai_chart_with_api.html`
HTML/JavaScript ที่เชื่อมต่อกับ API Server เพื่อคำนวณจากข้อมูลจริง

**การใช้งาน:**
1. รัน API Server ก่อน (ดูคำแนะนำใน `api_server.py`)
2. เปิดไฟล์ด้วยเว็บเบราว์เซอร์
3. กรอกข้อมูลวันเวลาเกิด
4. คลิก "คำนวณดวงชะตา"

**หมายเหตุ:** ถ้า API Server รันที่ port อื่นหรือ URL อื่น ให้แก้ไขค่า `API_URL` ในไฟล์

## ข้อมูลที่ต้องกรอก

| ฟิลด์ | คำอธิบาย | ตัวอย่าง |
|------|---------|---------|
| ปี | ปี ค.ศ. | 2025 |
| เดือน | เดือน (1-12) | 10 |
| วัน | วัน (1-31) | 25 |
| ชั่วโมง | ชั่วโมง (0-23) | 19 |
| นาที | นาที (0-59) | 0 |
| วินาที | วินาที (0-59) | 0 |
| ละติจูด | ละติจูดของสถานที่เกิด | 13.7563 (กรุงเทพฯ) |
| ลองจิจูด | ลองจิจูดของสถานที่เกิด | 100.5018 (กรุงเทพฯ) |
| เขตเวลา | UTC offset (ชั่วโมง) | 7 (ประเทศไทย) |

## ผลลัพธ์ที่ได้

### ตำแหน่งดาวเคราะห์
- **องศา (degree)**: ตำแหน่งในระบบพิกัดท้องฟ้า (0-360°)
- **ราศี (zodiac)**: ราศีที่ดาวอยู่ (เมษ, พฤษภ, ฯลฯ)
- **องศาในราศี (degree_in_sign)**: องศาภายในราศีนั้น (0-30°)

### ลัคนา (Ascendant)
- จุดตัดขอบฟ้าด้านตะวันออกกับระนาบสุริยวิถี ณ เวลาเกิด
- เป็นจุดเริ่มต้นของบ้านที่ 1

### บ้าน 12 หลัง (Houses)
- แบ่งท้องฟ้าออกเป็น 12 ส่วน
- ใช้ระบบ Placidus House System

## Swiss Ephemeris

Swiss Ephemeris เป็นไลบรารีมาตรฐานสำหรับการคำนวณตำแหน่งดาวเคราะห์ที่มีความแม่นยำสูงสุด

**คุณสมบัติ:**
- ความแม่นยำ: 0.001 อาร์ควินาที
- ช่วงเวลา: 8,000 ปี (13,000 BCE - 17,000 CE)
- อ้างอิงข้อมูลจาก NASA JPL
- รองรับดาวเคราะห์, ดาวฤกษ์, และจุดพิเศษต่างๆ

**การติดตั้ง:**
```bash
# Python
pip install pyswisseph

# Node.js
npm install swisseph
```

## การพัฒนาต่อ

### 1. เพิ่มการคำนวณเฉพาะทางโหราศาสตร์ไทย
- อันโตนาทีสามัญ (การวางลัคนาแบบไทย)
- ตรียางค์และนวางค์
- ทักษา, ตรีวัย, มหาทักษา

### 2. ปรับปรุงการแสดงผล
- เพิ่ม Aspects (มุมสัมพันธ์ระหว่างดาว)
- แสดงข้อมูลเพิ่มเติม (ดาวย้อนศร, ความเร็วดาว)
- ปรับแต่งสีและรูปแบบตามความต้องการ

### 3. เพิ่มฟีเจอร์
- บันทึกและโหลดข้อมูลดวงชะตา
- พิมพ์หรือ Export เป็น PDF
- เปรียบเทียบดวงชะตาหลายดวง
- คำนวณดวงชะตารายวัน/รายเดือน/รายปี

## แหล่งข้อมูลเพิ่มเติม

- [Swiss Ephemeris Documentation](https://www.astro.com/swisseph/swephinfo_e.htm)
- [pyswisseph Documentation](https://astrorigin.com/pyswisseph/)
- [D3.js Documentation](https://d3js.org/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

## License

โปรเจกต์นี้ใช้ Swiss Ephemeris ซึ่งเป็น Dual License:
- AGPL (สำหรับโปรเจกต์ Open Source)
- Commercial License (สำหรับโปรเจกต์เชิงพาณิชย์)

กรุณาศึกษาข้อกำหนดการใช้งานที่ https://www.astro.com/swisseph/

## ผู้พัฒนา

สร้างโดย Manus AI สำหรับการศึกษาและพัฒนาโปรแกรมโหราศาสตร์ไทย
