"""
FastAPI Server สำหรับคำนวณตำแหน่งดาวเคราะห์
Thai Astrology Chart API

ติดตั้ง: pip install fastapi uvicorn pyswisseph
รันเซิร์ฟเวอร์: uvicorn api_server:app --reload --host 0.0.0.0 --port 8000
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
import swisseph as swe

app = FastAPI(
    title="Thai Astrology Chart API",
    description="API สำหรับคำนวณตำแหน่งดาวเคราะห์ตามหลักโหราศาสตร์ไทย",
    version="1.0.0"
)

# เปิด CORS เพื่อให้ Frontend เรียกใช้ได้
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ในการใช้งานจริงควรระบุ domain ที่อนุญาต
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BirthData(BaseModel):
    """โมเดลสำหรับข้อมูลวันเวลาเกิด"""
    year: int = Field(..., description="ปี ค.ศ.", example=2025)
    month: int = Field(..., ge=1, le=12, description="เดือน (1-12)", example=10)
    day: int = Field(..., ge=1, le=31, description="วัน (1-31)", example=25)
    hour: int = Field(..., ge=0, le=23, description="ชั่วโมง (0-23)", example=19)
    minute: int = Field(..., ge=0, le=59, description="นาที (0-59)", example=0)
    second: int = Field(0, ge=0, le=59, description="วินาที (0-59)", example=0)
    latitude: float = Field(13.7563, description="ละติจูด", example=13.7563)
    longitude: float = Field(100.5018, description="ลองจิจูด", example=100.5018)
    timezone_offset: int = Field(7, description="UTC offset (ชั่วโมง)", example=7)


class PlanetPosition(BaseModel):
    """โมเดลสำหรับตำแหน่งดาวเคราะห์"""
    degree: float
    zodiac_index: int
    zodiac_thai: str
    zodiac_en: str
    degree_in_sign: float


class ChartResponse(BaseModel):
    """โมเดลสำหรับผลลัพธ์ที่ส่งกลับ"""
    planets: dict
    ascendant: PlanetPosition
    houses: list
    birth_info: dict


# ชื่อราศี
ZODIAC_NAMES_THAI = [
    'เมษ', 'พฤษภ', 'เมถุน', 'กรกฎ', 'สิงห์', 'กันย์',
    'ตุลย์', 'พิจิก', 'ธนู', 'มกร', 'กุมภ์', 'มีน'
]

ZODIAC_NAMES_EN = [
    'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
    'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
]

# รายชื่อดาวเคราะห์
PLANETS = {
    'Sun': swe.SUN,
    'Moon': swe.MOON,
    'Mercury': swe.MERCURY,
    'Venus': swe.VENUS,
    'Mars': swe.MARS,
    'Jupiter': swe.JUPITER,
    'Saturn': swe.SATURN,
    'Rahu': swe.TRUE_NODE,
}


def degree_to_zodiac(degree: float) -> dict:
    """แปลงองศาเป็นข้อมูลราศี"""
    zodiac_index = int(degree / 30)
    degree_in_sign = degree % 30
    
    return {
        'degree': round(degree, 4),
        'zodiac_index': zodiac_index,
        'zodiac_thai': ZODIAC_NAMES_THAI[zodiac_index],
        'zodiac_en': ZODIAC_NAMES_EN[zodiac_index],
        'degree_in_sign': round(degree_in_sign, 4)
    }


def calculate_julian_day(year: int, month: int, day: int, hour: int, minute: int, second: int, timezone_offset: int) -> float:
    """คำนวณ Julian Day จากวันเวลา"""
    # แปลงเป็น UTC
    utc_hour = hour - timezone_offset + minute / 60.0 + second / 3600.0
    
    # ปรับวันที่ถ้า hour เป็นลบหรือเกิน 24
    utc_day = day
    if utc_hour < 0:
        utc_hour += 24
        utc_day -= 1
    elif utc_hour >= 24:
        utc_hour -= 24
        utc_day += 1
    
    jd = swe.julday(year, month, utc_day, utc_hour, swe.GREG_CAL)
    return jd


@app.get("/")
async def root():
    """หน้าแรกของ API - ส่ง HTML file ถ้ามี"""
    static_file = "static/index.html"
    if os.path.exists(static_file):
        return FileResponse(static_file)
    return {
        "message": "Thai Astrology Chart API",
        "version": "1.0.0",
        "endpoints": {
            "calculate": "/api/calculate (POST)",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }


@app.post("/api/calculate", response_model=dict)
async def calculate_chart(birth_data: BirthData):
    """
    คำนวณตำแหน่งดาวเคราะห์จากข้อมูลวันเวลาเกิด
    
    Returns:
        dict: ตำแหน่งดาวเคราะห์ทั้งหมด พร้อมลัคนาและบ้าน 12 หลัง
    """
    try:
        # คำนวณ Julian Day
        jd = calculate_julian_day(
            birth_data.year, birth_data.month, birth_data.day,
            birth_data.hour, birth_data.minute, birth_data.second,
            birth_data.timezone_offset
        )
        
        # เก็บผลลัพธ์
        positions = {}
        
        # คำนวณตำแหน่งดาวเคราะห์
        for planet_name, planet_id in PLANETS.items():
            result = swe.calc_ut(jd, planet_id, swe.FLG_SWIEPH)
            longitude_deg = result[0][0]
            positions[planet_name] = degree_to_zodiac(longitude_deg)
        
        # คำนวณเกตุ (ตรงข้ามราหู)
        rahu_degree = positions['Rahu']['degree']
        ketu_degree = (rahu_degree + 180) % 360
        positions['Ketu'] = degree_to_zodiac(ketu_degree)
        
        # คำนวณลัคนาและบ้าน
        cusps, ascmc = swe.houses(jd, birth_data.latitude, birth_data.longitude, b'P')
        ascendant_degree = ascmc[0]
        ascendant_info = degree_to_zodiac(ascendant_degree)
        
        # สร้างผลลัพธ์
        result = {
            'planets': positions,
            'ascendant': ascendant_info,
            'houses': [round(cusps[i], 4) for i in range(len(cusps))],
            'birth_info': {
                'date': f"{birth_data.year}-{birth_data.month:02d}-{birth_data.day:02d}",
                'time': f"{birth_data.hour:02d}:{birth_data.minute:02d}:{birth_data.second:02d}",
                'latitude': birth_data.latitude,
                'longitude': birth_data.longitude,
                'timezone_offset': birth_data.timezone_offset
            }
        }
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating chart: {str(e)}")


@app.get("/api/test")
async def test_calculation():
    """ทดสอบการคำนวณด้วยข้อมูลตัวอย่าง"""
    birth_data = BirthData(
        year=2025,
        month=10,
        day=25,
        hour=19,
        minute=0,
        second=0,
        latitude=13.7563,
        longitude=100.5018,
        timezone_offset=7
    )
    return await calculate_chart(birth_data)


if __name__ == "__main__":
    import uvicorn
    print("Starting Thai Astrology Chart API Server...")
    print("API Documentation: http://localhost:8000/docs")
    print("Alternative Docs: http://localhost:8000/redoc")
    uvicorn.run(app, host="0.0.0.0", port=8000)
