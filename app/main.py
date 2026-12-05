import os
import socket
import time
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
DEPLOYED_BY = os.getenv("DEPLOYED_BY", "I Putu Rizky Andika")
START_TIME = time.time()

app = FastAPI(title="Campus Room Booking API", version=APP_VERSION)

rooms_db = [
    {"room_code": "LAB-TI-01", "room_name": "Laboratorium Cloud & DevOps", "capacity": 40, "status": "AVAILABLE"},
    {"room_code": "LAB-TI-02", "room_name": "Laboratorium Keamanan Siber", "capacity": 35, "status": "AVAILABLE"},
    {"room_code": "R-SIDANG-A", "room_name": "Ruang Sidang Tugas Akhir", "capacity": 20, "status": "BOOKED"},
]

bookings_db = []

class BookingRequest(BaseModel):
    room_code: str
    borrower_name: str
    purpose: str

@app.get("/")
def root():
    return {
        "service": "Campus Room Booking & Availability API",
        "version": APP_VERSION,
        "deployed_by": DEPLOYED_BY,
        "docs_url": "/docs",
        "health_url": "/healthz"
    }

@app.get("/healthz")
def health_check():
    # Simulasi kegagalan startup untuk pengujian Auto-Rollback pada Tahap 5
    if os.getenv("SIMULATE_BROKEN_RELEASE", "false").lower() == "true":
        raise HTTPException(status_code=503, detail="Simulated critical failure on new release")

    return {
        "status": "healthy",
        "http_code": 200,
        "version": APP_VERSION,
        "deployed_by": DEPLOYED_BY,
        "container_id": socket.gethostname(),
        "uptime_seconds": round(time.time() - START_TIME, 2),
        "timestamp_utc": datetime.now(timezone.utc).isoformat()
    }

@app.get("/api/rooms")
def list_rooms():
    return {
        "total": len(rooms_db),
        "rooms": rooms_db
    }

@app.post("/api/bookings")
def create_booking(req: BookingRequest):
    for room in rooms_db:
        if room["room_code"] == req.room_code:
            if room["status"] != "AVAILABLE":
                raise HTTPException(status_code=400, detail="Ruangan sedang tidak tersedia")
            room["status"] = "BOOKED"
            booking_record = req.model_dump()
            booking_record["timestamp"] = datetime.now(timezone.utc).isoformat()
            bookings_db.append(booking_record)
            return {"message": "Reservasi berhasil", "booking": booking_record}
    raise HTTPException(status_code=404, detail="Kode ruangan tidak ditemukan")