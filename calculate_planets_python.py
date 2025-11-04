"""
Thai Astrology Chart Calculator using Swiss Ephemeris
คำนวณตำแหน่งดาวเคราะห์สำหรับแผนภูมิโหราศาสตร์ไทย

ติดตั้ง: pip install pyswisseph
"""

import swisseph as swe
from datetime import datetime, timezone, timedelta
import json

class ThaiAstrologyCalculator:
    """คลาสสำหรับคำนวณตำแหน่งดาวเคราะห์ตามหลักโหราศาสตร์ไทย"""
    
    def __init__(self):
        """กำหนดค่าเริ่มต้น"""
        # ตั้งค่า path สำหรับ ephemeris files (ถ้าไม่ระบุจะใช้ built-in Moshier ephemeris)
        # swe.set_ephe_path('/path/to/ephemeris/files')
        
        # รายชื่อดาวเคราะห์ที่ใช้ในโหราศาสตร์ไทย
        self.planets = {
            'Sun': swe.SUN,           # อาทิตย์
            'Moon': swe.MOON,         # จันทร์
            'Mercury': swe.MERCURY,   # พุธ
            'Venus': swe.VENUS,       # ศุกร์
            'Mars': swe.MARS,         # อังคาร
            'Jupiter': swe.JUPITER,   # พฤหัสบดี
            'Saturn': swe.SATURN,     # เสาร์
            'Rahu': swe.TRUE_NODE,    # ราหู (North Node)
        }
        
        # ชื่อราศี 12 ราศี
        self.zodiac_names_thai = [
            'เมษ', 'พฤษภ', 'เมถุน', 'กรกฎ', 'สิงห์', 'กันย์',
            'ตุลย์', 'พิจิก', 'ธนู', 'มกร', 'กุมภ์', 'มีน'
        ]
        
        self.zodiac_names_en = [
            'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
            'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
        ]
    
    def datetime_to_julian_day(self, dt):
        """
        แปลง datetime เป็น Julian Day Number
        
        Args:
            dt: datetime object (ควรเป็น UTC)
        
        Returns:
            float: Julian Day Number
        """
        year = dt.year
        month = dt.month
        day = dt.day
        hour = dt.hour + dt.minute / 60.0 + dt.second / 3600.0
        
        # swe.julday(year, month, day, hour, calendar_flag)
        # calendar_flag: SE_GREG_CAL (1) = Gregorian, SE_JUL_CAL (0) = Julian
        jd = swe.julday(year, month, day, hour, swe.GREG_CAL)
        return jd
    
    def calculate_planetary_positions(self, birth_datetime, latitude=13.7563, longitude=100.5018):
        """
        คำนวณตำแหน่งดาวเคราะห์ทั้งหมด
        
        Args:
            birth_datetime: datetime object ของวันเวลาเกิด (local time)
            latitude: ละติจูด (default: กรุงเทพฯ)
            longitude: ลองจิจูด (default: กรุงเทพฯ)
        
        Returns:
            dict: ตำแหน่งดาวเคราะห์แต่ละดวง
        """
        # แปลงเป็น UTC (สำหรับประเทศไทย UTC+7)
        # ถ้า birth_datetime เป็น naive datetime ให้ถือว่าเป็น local time
        if birth_datetime.tzinfo is None:
            # สมมติว่าเป็นเวลาประเทศไทย (UTC+7)
            birth_datetime = birth_datetime.replace(tzinfo=timezone(timedelta(hours=7)))
        
        # แปลงเป็น UTC
        birth_datetime_utc = birth_datetime.astimezone(timezone.utc)
        
        # แปลงเป็น Julian Day
        jd = self.datetime_to_julian_day(birth_datetime_utc)
        
        # เก็บผลลัพธ์
        positions = {}
        
        # คำนวณตำแหน่งดาวเคราะห์แต่ละดวง
        for planet_name, planet_id in self.planets.items():
            # swe.calc_ut(jd, planet_id, flags)
            # flags: SEFLG_SWIEPH (2) = Swiss Ephemeris
            #        SEFLG_SPEED (256) = รวมความเร็ว
            result = swe.calc_ut(jd, planet_id, swe.FLG_SWIEPH)
            
            # result คือ tuple: (position_data, return_flag)
            # position_data[0] = longitude (องศา 0-360)
            # position_data[1] = latitude
            # position_data[2] = distance
            # position_data[3] = speed in longitude
            
            longitude_deg = result[0][0]
            
            # แปลงเป็นข้อมูลที่ใช้งานได้
            zodiac_info = self.degree_to_zodiac(longitude_deg)
            
            positions[planet_name] = {
                'degree': round(longitude_deg, 4),
                'zodiac_index': zodiac_info['zodiac_index'],
                'zodiac_thai': zodiac_info['zodiac_thai'],
                'zodiac_en': zodiac_info['zodiac_en'],
                'degree_in_sign': round(zodiac_info['degree_in_sign'], 4)
            }
        
        # คำนวณเกตุ (Ketu) = ตรงข้ามกับราหู 180 องศา
        rahu_degree = positions['Rahu']['degree']
        ketu_degree = (rahu_degree + 180) % 360
        zodiac_info = self.degree_to_zodiac(ketu_degree)
        
        positions['Ketu'] = {
            'degree': round(ketu_degree, 4),
            'zodiac_index': zodiac_info['zodiac_index'],
            'zodiac_thai': zodiac_info['zodiac_thai'],
            'zodiac_en': zodiac_info['zodiac_en'],
            'degree_in_sign': round(zodiac_info['degree_in_sign'], 4)
        }
        
        # คำนวณลัคนา (Ascendant)
        ascendant = self.calculate_ascendant(jd, latitude, longitude)
        positions['Ascendant'] = ascendant
        
        return positions
    
    def calculate_ascendant(self, jd, latitude, longitude):
        """
        คำนวณลัคนา (Ascendant) และบ้าน 12 หลัง
        
        Args:
            jd: Julian Day Number
            latitude: ละติจูด
            longitude: ลองจิจูด
        
        Returns:
            dict: ข้อมูลลัคนาและบ้าน
        """
        # swe.houses(jd, lat, lon, house_system)
        # house_system: b'P' = Placidus, b'K' = Koch, b'E' = Equal
        cusps, ascmc = swe.houses(jd, latitude, longitude, b'P')
        
        # cusps = array ของ 13 ตัว (cusps[0] ไม่ใช้, cusps[1-12] คือบ้าน 1-12)
        # ascmc[0] = Ascendant (ลัคนา)
        # ascmc[1] = MC (Medium Coeli)
        
        ascendant_degree = ascmc[0]
        zodiac_info = self.degree_to_zodiac(ascendant_degree)
        
        return {
            'degree': round(ascendant_degree, 4),
            'zodiac_index': zodiac_info['zodiac_index'],
            'zodiac_thai': zodiac_info['zodiac_thai'],
            'zodiac_en': zodiac_info['zodiac_en'],
            'degree_in_sign': round(zodiac_info['degree_in_sign'], 4),
            'houses': [round(cusps[i], 4) for i in range(len(cusps))]
        }
    
    def degree_to_zodiac(self, degree):
        """
        แปลงองศา (0-360) เป็นราศีและองศาในราศี
        
        Args:
            degree: องศา 0-360
        
        Returns:
            dict: ข้อมูลราศี
        """
        # แต่ละราศีมี 30 องศา
        zodiac_index = int(degree / 30)
        degree_in_sign = degree % 30
        
        return {
            'zodiac_index': zodiac_index,
            'zodiac_thai': self.zodiac_names_thai[zodiac_index],
            'zodiac_en': self.zodiac_names_en[zodiac_index],
            'degree_in_sign': degree_in_sign
        }
    
    def format_position(self, planet_name, position_data):
        """
        จัดรูปแบบข้อมูลตำแหน่งดาวให้อ่านง่าย
        
        Args:
            planet_name: ชื่อดาว
            position_data: ข้อมูลตำแหน่ง
        
        Returns:
            str: ข้อความที่จัดรูปแบบแล้ว
        """
        return f"{planet_name}: {position_data['degree']:.2f}° ({position_data['zodiac_thai']} {position_data['degree_in_sign']:.2f}°)"


def main():
    """ตัวอย่างการใช้งาน"""
    
    # สร้าง calculator
    calc = ThaiAstrologyCalculator()
    
    # ตัวอย่างข้อมูลวันเวลาเกิด
    # วันที่ 25 ตุลาคม 2568 เวลา 19:00 น.
    birth_date = datetime(2025, 10, 25, 19, 0, 0)
    
    # พิกัดกรุงเทพฯ
    latitude = 13.7563
    longitude = 100.5018
    
    print("=" * 60)
    print("Thai Astrology Chart Calculator")
    print("=" * 60)
    print(f"วันเวลาเกิด: {birth_date.strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"สถานที่: ละติจูด {latitude}, ลองจิจูด {longitude}")
    print("=" * 60)
    
    # คำนวณตำแหน่งดาวเคราะห์
    positions = calc.calculate_planetary_positions(birth_date, latitude, longitude)
    
    # แสดงผลลัพธ์
    print("\nตำแหน่งดาวเคราะห์:")
    print("-" * 60)
    
    planet_names_thai = {
        'Sun': 'อาทิตย์',
        'Moon': 'จันทร์',
        'Mercury': 'พุธ',
        'Venus': 'ศุกร์',
        'Mars': 'อังคาร',
        'Jupiter': 'พฤหัสบดี',
        'Saturn': 'เสาร์',
        'Rahu': 'ราหู',
        'Ketu': 'เกตุ',
        'Ascendant': 'ลัคนา'
    }
    
    for planet_en, planet_thai in planet_names_thai.items():
        if planet_en in positions:
            data = positions[planet_en]
            print(f"{planet_thai:8s} ({planet_en:10s}): {data['degree']:7.2f}° "
                  f"({data['zodiac_thai']:4s} {data['degree_in_sign']:5.2f}°)")
    
    # แสดงข้อมูลบ้าน 12 หลัง
    if 'houses' in positions['Ascendant']:
        print("\n" + "=" * 60)
        print("บ้าน 12 หลัง (Houses):")
        print("-" * 60)
        for i, house_degree in enumerate(positions['Ascendant']['houses'], 1):
            zodiac_info = calc.degree_to_zodiac(house_degree)
            print(f"บ้านที่ {i:2d}: {house_degree:7.2f}° ({zodiac_info['zodiac_thai']})")
    
    # Export เป็น JSON สำหรับใช้กับ Frontend
    print("\n" + "=" * 60)
    print("JSON Output (สำหรับ Frontend):")
    print("-" * 60)
    
    # สร้าง JSON ในรูปแบบที่ Frontend ต้องการ
    output_data = {
        'planets': {},
        'birth_info': {
            'date': birth_date.strftime('%Y-%m-%d'),
            'time': birth_date.strftime('%H:%M:%S'),
            'latitude': latitude,
            'longitude': longitude
        }
    }
    
    # เพิ่มข้อมูลดาวเคราะห์
    for planet_name, data in positions.items():
        if planet_name != 'Ascendant':
            output_data['planets'][planet_name] = data['degree']
    
    # เพิ่มลัคนาและบ้าน
    output_data['ascendant'] = positions['Ascendant']['degree']
    output_data['houses'] = positions['Ascendant'].get('houses', [])
    
    print(json.dumps(output_data, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
