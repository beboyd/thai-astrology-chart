# คู่มือการ Deploy โปรแกรมโหราศาสตร์ไทย

## ภาพรวม

โปรเจกต์นี้สามารถ deploy ได้หลายแพลตฟอร์ม โดยแต่ละแพลตฟอร์มมีข้อดีข้อเสียแตกต่างกัน

## ตัวเลือก Deployment Platforms

| Platform | ราคา | ข้อดี | ข้อเสีย | เหมาะกับ |
|----------|------|-------|---------|----------|
| **Railway** | $5/month (500 ชม. ฟรี) | ง่าย, รวดเร็ว, รองรับ Dockerfile | จำกัดเวลาใช้งานฟรี | Production, Prototype |
| **Render** | ฟรี (มีข้อจำกัด) | ฟรีตลอดไป, Auto-deploy | Spin down เมื่อไม่ใช้งาน | Demo, Portfolio |
| **Fly.io** | ฟรี (3 shared-cpu) | Global deployment, ฟรีมาก | ซับซ้อนกว่า | Production |
| **Vercel** | ฟรี | Serverless, CDN ทั่วโลก | จำกัด execution time | Frontend + Serverless API |
| **Heroku** | $5-7/month | Mature, เสถียร | ไม่มี free tier แล้ว | Production |
| **DigitalOcean** | $4-6/month | Full control, VPS | ต้องจัดการเอง | Production, Custom |

## 1️⃣ Deploy บน Railway (แนะนำ)

Railway เป็นแพลตฟอร์มที่ใช้งานง่ายที่สุดและรองรับ Python/FastAPI ได้ดีมาก

### ขั้นตอนการ Deploy

#### วิธีที่ 1: Deploy จาก GitHub (แนะนำ)

1. **สร้าง GitHub Repository**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/thai-astrology-chart.git
   git push -u origin main
   ```

2. **เข้าสู่ Railway**
   - ไปที่ https://railway.app/
   - สมัครสมาชิกด้วย GitHub account
   - คลิก "New Project"

3. **เชื่อมต่อ GitHub Repository**
   - เลือก "Deploy from GitHub repo"
   - เลือก repository ที่สร้างไว้
   - Railway จะตรวจจับ `Dockerfile` และ deploy อัตโนมัติ

4. **ตั้งค่า Environment Variables (ถ้าจำเป็น)**
   - ไปที่ Settings → Variables
   - เพิ่ม `PORT=8000` (Railway จะตั้งค่าให้อัตโนมัติ)

5. **รอการ Deploy เสร็จสิ้น**
   - Railway จะ build และ deploy ให้อัตโนมัติ
   - เมื่อเสร็จจะได้ URL เช่น `https://your-app.railway.app`

#### วิธีที่ 2: Deploy ด้วย Railway CLI

1. **ติดตั้ง Railway CLI**
   ```bash
   # macOS/Linux
   curl -fsSL https://railway.app/install.sh | sh
   
   # Windows (PowerShell)
   iwr https://railway.app/install.ps1 | iex
   ```

2. **Login และ Deploy**
   ```bash
   railway login
   railway init
   railway up
   ```

3. **เปิด URL**
   ```bash
   railway open
   ```

### ไฟล์ที่จำเป็นสำหรับ Railway

- ✅ `Dockerfile` - สร้างไว้แล้ว
- ✅ `requirements.txt` - สร้างไว้แล้ว
- ✅ `railway.json` - สร้างไว้แล้ว (optional)
- ✅ `.dockerignore` - สร้างไว้แล้ว

### ตรวจสอบ Logs

```bash
railway logs
```

---

## 2️⃣ Deploy บน Render

Render มี free tier ที่ดี แต่จะ spin down เมื่อไม่มีการใช้งาน (cold start ~30 วินาที)

### ขั้นตอนการ Deploy

1. **Push โค้ดไปที่ GitHub** (เหมือน Railway)

2. **สร้าง Web Service บน Render**
   - ไปที่ https://render.com/
   - คลิก "New +" → "Web Service"
   - เชื่อมต่อ GitHub repository

3. **ตั้งค่า**
   - **Name**: `thai-astrology-chart`
   - **Environment**: `Docker`
   - **Region**: `Singapore` (ใกล้ไทยที่สุด)
   - **Instance Type**: `Free`

4. **Deploy**
   - คลิก "Create Web Service"
   - รอ 5-10 นาที

### ไฟล์ที่จำเป็น

- ✅ `Dockerfile`
- ✅ `requirements.txt`

---

## 3️⃣ Deploy บน Fly.io

Fly.io มี free tier ที่ดีมาก (3 shared-cpu VMs ฟรี) และรองรับ global deployment

### ขั้นตอนการ Deploy

1. **ติดตั้ง Fly CLI**
   ```bash
   # macOS/Linux
   curl -L https://fly.io/install.sh | sh
   
   # Windows
   powershell -Command "iwr https://fly.io/install.ps1 -useb | iex"
   ```

2. **Login และสร้างแอป**
   ```bash
   fly auth login
   fly launch
   ```

3. **ตอบคำถาม**
   - App name: `thai-astrology-chart` (หรือชื่ออื่น)
   - Region: `Singapore (sin)`
   - Database: `No`
   - Deploy now: `Yes`

4. **เปิดแอป**
   ```bash
   fly open
   ```

### ไฟล์ที่จำเป็น

- ✅ `Dockerfile`
- ✅ `requirements.txt`
- `fly.toml` (สร้างอัตโนมัติโดย `fly launch`)

---

## 4️⃣ Deploy บน Vercel (Serverless)

Vercel เหมาะกับ Frontend + Serverless API แต่มีข้อจำกัดเรื่อง execution time (10 วินาที สำหรับ free tier)

### ขั้นตอนการ Deploy

1. **ติดตั้ง Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **สร้างไฟล์ `vercel.json`**
   ```json
   {
     "builds": [
       {
         "src": "api_server.py",
         "use": "@vercel/python"
       }
     ],
     "routes": [
       {
         "src": "/(.*)",
         "dest": "api_server.py"
       }
     ]
   }
   ```

3. **Deploy**
   ```bash
   vercel
   ```

**หมายเหตุ**: Vercel อาจไม่เหมาะกับโปรเจกต์นี้เพราะ `pyswisseph` ต้องการ compile และอาจใช้เวลานาน

---

## 5️⃣ Deploy บน DigitalOcean App Platform

DigitalOcean มี App Platform ที่รองรับ Dockerfile และมีราคาเริ่มต้น $5/เดือน

### ขั้นตอนการ Deploy

1. **สร้าง App**
   - ไปที่ https://cloud.digitalocean.com/apps
   - คลิก "Create App"
   - เลือก GitHub repository

2. **ตั้งค่า**
   - **Type**: Web Service
   - **Dockerfile Path**: `Dockerfile`
   - **HTTP Port**: `8000`

3. **เลือก Plan**
   - Basic: $5/month

4. **Deploy**

---

## 🔧 การแก้ไขปัญหาที่พบบ่อย

### ปัญหา: pyswisseph ติดตั้งไม่ได้

**วิธีแก้**: ใช้ Dockerfile ที่มี gcc compiler

```dockerfile
RUN apt-get update && apt-get install -y gcc
```

### ปัญหา: Port binding error

**วิธีแก้**: ใช้ environment variable `PORT`

```python
import os
port = int(os.getenv("PORT", 8000))
uvicorn.run(app, host="0.0.0.0", port=port)
```

หรือใน Dockerfile:
```dockerfile
CMD uvicorn api_server:app --host 0.0.0.0 --port ${PORT:-8000}
```

### ปัญหา: Static files ไม่แสดง

**วิธีแก้**: ตรวจสอบว่า `static/index.html` อยู่ใน Docker image

```dockerfile
COPY static/ ./static/
```

### ปัญหา: CORS Error

**วิธีแก้**: ตรวจสอบ CORS middleware ใน `api_server.py`

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ใน production ควรระบุ domain ที่อนุญาต
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 📊 เปรียบเทียบ Deployment Options

### สำหรับ Demo/Portfolio
- ✅ **Render** (ฟรี, แต่มี cold start)
- ✅ **Fly.io** (ฟรี 3 VMs, ไม่มี cold start)

### สำหรับ Production
- ✅ **Railway** (ง่าย, เร็ว, เสถียร)
- ✅ **Fly.io** (global, ราคาดี)
- ✅ **DigitalOcean** (full control)

### สำหรับ Development/Testing
- ✅ **Railway** (deploy ง่าย, auto-deploy จาก GitHub)

---

## 🚀 คำแนะนำ

1. **เริ่มต้นด้วย Railway** - ง่ายที่สุด มี free tier 500 ชั่วโมง/เดือน
2. **ใช้ GitHub** - เพื่อ auto-deploy และ version control
3. **ตั้งค่า Custom Domain** - หลังจาก deploy สำเร็จ
4. **Monitor Logs** - ตรวจสอบ error และ performance
5. **Backup Database** - ถ้ามีการเก็บข้อมูล

---

## 📝 Checklist ก่อน Deploy

- [ ] ทดสอบโค้ดใน local environment
- [ ] สร้าง `requirements.txt` ที่ครบถ้วน
- [ ] ตรวจสอบ `Dockerfile` ทำงานได้
- [ ] ตั้งค่า environment variables
- [ ] ทดสอบ API endpoints
- [ ] ตรวจสอบ CORS settings
- [ ] เตรียม static files (HTML, CSS, JS)
- [ ] Push โค้ดไปที่ GitHub
- [ ] เลือก deployment platform
- [ ] Deploy และทดสอบ

---

## 🔗 แหล่งข้อมูลเพิ่มเติม

- [Railway Documentation](https://docs.railway.app/)
- [Render Documentation](https://render.com/docs)
- [Fly.io Documentation](https://fly.io/docs/)
- [FastAPI Deployment Guide](https://fastapi.tiangolo.com/deployment/)
- [Docker Documentation](https://docs.docker.com/)
