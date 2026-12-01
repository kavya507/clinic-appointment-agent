from fastapi import FastAPI
from app.db import get_connection
from app.scheduling.availability import free_slots
from app.scheduling.bookings import book_slot, cancel_appointment, reschedule_appointment
from fastapi import HTTPException
from pydantic import BaseModel

class Booking(BaseModel):
    patient_id: str
    slot_id: int
    reason: str

class Reschedule(BaseModel):
    appointment_id: int
    patient_id: str
    new_slot_id: int

class Cancellation(BaseModel):
    appointment_id: int
    patient_id: str
    cancel_reason: str

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/slots")
def get_slots():
    conn = get_connection()
    try:
        return free_slots(conn)
    finally:
        conn.close()
        
@app.post("/bookings")
def create_appointment(booking: Booking):
    conn = get_connection()
    try:
        appointment_id = book_slot(conn, booking.patient_id, booking.slot_id, booking.reason)
        return {"appointment_id": appointment_id, "status": "booked"}
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    finally:
        conn.close()


@app.post("/cancellations")
def cance_existing_appointment(cancellation: Cancellation):
    conn = get_connection()
    try:
        appointment_id = cancel_appointment(
            conn, 
            cancellation.appointment_id, 
            cancellation.patient_id, 
            cancellation.cancel_reason)
        return {"appointment_id": appointment_id, "status": "cancelled"}
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    finally:
        conn.close()
        

@app.post("/reschedules")
def reschedule_existing_appointment(reschedule: Reschedule):
    conn = get_connection()
    try:
        appointment_id = reschedule_appointment(
            conn,
            reschedule.appointment_id,
            reschedule.patient_id,
            reschedule.new_slot_id,
        )
        return {"appointment_id": appointment_id, "status": "booked"}
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    finally:
        conn.close()