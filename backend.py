# Step 1 : Import Database Object

from database import init_db, Appointment, get_db

init_db()


# Step :3 Create Data Contracts using Pydantic Models
import datetime as dt
from pydantic import BaseModel 


class AppointmentRequest(BaseModel):
    patient_name : str
    reason: str
    start_time : dt.datetime

class AppointmentResponse(BaseModel):
    id : int 
    patient_name : str
    reason : str | None = None
    start_time : dt.datetime
    canceled : bool
    created_at :dt.datetime
    

class CancelAppointmentRequest(BaseModel):
    patient_name : str
    date : dt.datetime

class CancelAppointmentResponse(BaseModel):
    canceled_count : int

class ListAppointmentRequest(BaseModel):
    date : dt.date




# Step 2 : Create FastApi  application and endpoints pseduo code
from fastapi import FastAPI,HTTPException,Depends
from sqlalchemy.orm import Session

app = FastAPI()

# Schedule aapt
@app.post("/schedule_appointment/")
def schedule_appointment(request: AppointmentRequest, db:Session= Depends(get_db)):
    new_appointment = Appointment(
        patient_name= request.patient_name,
        reason = request.reason,
        start_time = request.start_time
    )
    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)
    
    # Vapi ke liye response me 'assistantResponse' add karna zaroori hai
    return {
        "id": new_appointment.id,
        "patient_name": new_appointment.patient_name,
        "reason": new_appointment.reason,
        "start_time": new_appointment.start_time,
        "canceled": new_appointment.canceled,
        "created_at": new_appointment.created_at,
        "assistantResponse": f"Perfect! I have successfully scheduled an appointment for {request.patient_name}."
    }


# Cancel appt
from sqlalchemy import select
@app.post("/cancel_appointment/")
def cancel_appointment(request: CancelAppointmentRequest, db:Session= Depends(get_db)):

    start_dt = dt.datetime.combine(request.date , dt.time.min)
    end_dt = start_dt + dt.timedelta(days=1)

    result = db.execute(
        select(Appointment)
        .where(Appointment.patient_name == request.patient_name)
        .where(Appointment.start_time >= start_dt)
        .where(Appointment.start_time < end_dt)
        .where(Appointment.canceled == False)
    )

    appointments = result.scalars().all()
    if not appointments:
        
        return {
            "error": "No matching appointment found",
            "assistantResponse": f"Sorry, I couldn't find any active appointments for {request.patient_name} on that date."
        }

    for appointment in appointments:
        appointment.canceled = True

    db.commit()

    return {
        "canceled_count": len(appointments),
        "assistantResponse": f"Successfully canceled the appointment for {request.patient_name}."
    }

# list appt

@app.get("/list_appointment/")
def list_appointment(date: dt.date, db:Session= Depends(get_db)):

    start_dt = dt.datetime.combine(date, dt.time.min)
    end_dt = start_dt + dt.timedelta(days=1)


    result = db.execute(
        select(Appointment)
        .where(Appointment.canceled== False)
        .where(Appointment.start_time >= start_dt)
        .where(Appointment.start_time < end_dt)
        .order_by(Appointment.start_time.asc())
    )

    book_appointments = []
    spoken_summary = f"For {date}, I found the following appointments: "
    
    appointments_list = result.scalars().all()
    if not appointments_list:
        spoken_summary = f"There are no appointments scheduled for {date}."

    for appointment in appointments_list:
        appt_time = appointment.start_time.strftime("%I:%M %p")
        spoken_summary += f"{appointment.patient_name} at {appt_time} for {appointment.reason or 'a checkup'}. "
        
        appointment_obj = {
            "id": appointment.id,
            "patient_name": appointment.patient_name,
            "reason": appointment.reason,
            "start_time": appointment.start_time,
            "canceled": appointment.canceled,
            "created_at": appointment.created_at
        }
        book_appointments.append(appointment_obj)
    
    return {
        "appointments": book_appointments,
        "assistantResponse": spoken_summary
    }

import uvicorn
#  NEW CORRECT WAY
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=4444)
