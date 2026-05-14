
# """
# Appointments — SQLite storage + FastAPI router
# """
# import sqlite3
# import uuid
# import logging
# from datetime import datetime
# from pathlib import Path
# from typing import Optional

# from fastapi import APIRouter, HTTPException
# from pydantic import BaseModel

# logger = logging.getLogger("mechserve.appointments")

# # ── DB path — always relative to project root ──────────────────────────────────
# # backend/api/appointments.py → parent → backend → parent → mechserve/
# DB_PATH = Path(__file__).resolve().parent.parent.parent / "appointments.db"
# logger.info(f"Database path: {DB_PATH}")


# # ── DB setup ───────────────────────────────────────────────────────────────────
# def get_db():
#     conn = sqlite3.connect(str(DB_PATH))
#     conn.row_factory = sqlite3.Row
#     return conn


# def init_db():
#     DB_PATH.parent.mkdir(parents=True, exist_ok=True)
#     conn = get_db()
#     conn.execute("""
#         CREATE TABLE IF NOT EXISTS appointments (
#             id                   TEXT PRIMARY KEY,
#             customer_name        TEXT NOT NULL,
#             phone                TEXT NOT NULL,
#             email                TEXT NOT NULL,
#             vehicle_make         TEXT NOT NULL,
#             vehicle_model        TEXT NOT NULL,
#             vehicle_year         TEXT NOT NULL,
#             problem_description  TEXT NOT NULL,
#             appointment_date     TEXT NOT NULL,
#             appointment_time     TEXT NOT NULL,
#             created_at           TEXT NOT NULL
#         )
#     """)
#     conn.commit()
#     conn.close()
#     logger.info(f"✅ Database initialised at {DB_PATH}")


# # ── Available slots ────────────────────────────────────────────────────────────
# # ALL_SLOTS = [
# #     "9:00 AM", "10:00 AM", "11:00 AM",
# #     "12:00 PM",
# #     "1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM",
# # ]
# ALL_SLOTS = [
#     "9:00 AM", "10:00 AM", "11:00 AM",
#     "12:00 PM",
#     "1:00 PM",
# ]

# # ── Store ──────────────────────────────────────────────────────────────────────
# class AppointmentStore:

#     def get_booked_slots(self, date: str) -> list[str]:
#         try:
#             conn = get_db()
#             rows = conn.execute(
#                 "SELECT appointment_time FROM appointments WHERE appointment_date = ?",
#                 (date,)
#             ).fetchall()
#             conn.close()
#             return [r["appointment_time"] for r in rows]
#         except Exception as e:
#             logger.error(f"get_booked_slots error: {e}")
#             return []

#     def get_available_slots(self, date: str) -> list[str]:
#         booked = self.get_booked_slots(date)
#         return [s for s in ALL_SLOTS if s not in booked]

#     def create_appointment(self, status: str = "pending", **kwargs) -> dict:
#         appt_id    = str(uuid.uuid4())[:8].upper()
#         created_at = datetime.now().isoformat()

#         logger.info(f"💾 Saving appointment: {kwargs}")

#         conn = get_db()
#         try:
#             conn.execute("""
#                 INSERT INTO appointments
#                     (id, customer_name, phone, email,
#                      vehicle_make, vehicle_model, vehicle_year,
#                      problem_description,
#                      appointment_date, appointment_time,
#                      created_at, status)
#                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#             """, (
#                 appt_id,
#                 kwargs["customer_name"],
#                 kwargs["phone"],
#                 kwargs["email"],
#                 kwargs["vehicle_make"],
#                 kwargs["vehicle_model"],
#                 kwargs["vehicle_year"],
#                 kwargs["problem_description"],
#                 kwargs["appointment_date"],
#                 kwargs["appointment_time"],
#                 created_at,
#                 status,
#             ))
#             conn.commit()
#             logger.info(f"✅ Appointment saved successfully — ID: {appt_id}")
#         except Exception as e:
#             conn.rollback()
#             logger.error(f"❌ DB insert failed: {e}")
#             raise
#         finally:
#             conn.close()

#         return {"id": appt_id, "created_at": created_at, "status": status, **kwargs}

#     def get_all(self) -> list[dict]:
#         try:
#             conn = get_db()
#             rows = conn.execute(
#                 "SELECT * FROM appointments ORDER BY appointment_date, appointment_time"
#             ).fetchall()
#             conn.close()
#             return [dict(r) for r in rows]
#         except Exception as e:
#             logger.error(f"get_all error: {e}")
#             return []

#     def delete(self, appt_id: str) -> bool:
#         try:
#             conn = get_db()
#             cur  = conn.execute("DELETE FROM appointments WHERE id = ?", (appt_id,))
#             conn.commit()
#             conn.close()
#             return cur.rowcount > 0
#         except Exception as e:
#             logger.error(f"delete error: {e}")
#             return False


# store = AppointmentStore()


# # ── Pydantic models ────────────────────────────────────────────────────────────
# class AppointmentIn(BaseModel):
#     customer_name:       str
#     phone:               str
#     email:               str
#     vehicle_make:        str
#     vehicle_model:       str
#     vehicle_year:        str
#     problem_description: str
#     appointment_date:    str
#     appointment_time:    str


# # ── Router ─────────────────────────────────────────────────────────────────────
# router = APIRouter(prefix="/api")


# @router.get("/appointments")
# def list_appointments():
#     appts = store.get_all()
#     return {"appointments": appts, "count": len(appts)}


# @router.post("/appointments")
# def create_appointment(data: AppointmentIn):
#     available = store.get_available_slots(data.appointment_date)
#     if data.appointment_time not in available:
#         raise HTTPException(
#             status_code=400,
#             detail=f"Slot '{data.appointment_time}' on {data.appointment_date} is already booked."
#         )
#     try:
#         appt = store.create_appointment(**data.model_dump())
#         return {"success": True, "appointment": appt}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Failed to save appointment: {str(e)}")


# @router.delete("/appointments/{appt_id}")
# def delete_appointment(appt_id: str):
#     if not store.delete(appt_id):
#         raise HTTPException(status_code=404, detail="Appointment not found.")
#     return {"success": True}


# @router.get("/slots")
# def available_slots(date: str):
#     return {
#         "date":      date,
#         "available": store.get_available_slots(date),
#         "booked":    store.get_booked_slots(date),
#     }


# @router.get("/db-info")
# def db_info():
#     """Debug endpoint — check DB path and record count."""
#     appts = store.get_all()
#     return {
#         "db_path":   str(DB_PATH),
#         "db_exists": DB_PATH.exists(),
#         "total":     len(appts),
#     }
#working
"""
Appointments — SQLite storage + FastAPI router

Changes:
  - Added `status` column: "pending" (call cut early) | "completed" (call finished)
  - AppointmentStore.create_appointment() accepts optional `status` (default "pending")
  - AppointmentStore.update_status(appt_id, status) — called by agent after call ends
  - New PATCH /api/appointments/{appt_id}/status endpoint
  - Existing DB auto-migrated: status column added if missing
"""
import sqlite3
import uuid
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

logger = logging.getLogger("mechserve.appointments")

# ── DB path — always relative to project root ──────────────────────────────────
# backend/api/appointments.py → parent → backend → parent → mechserve/
DB_PATH = Path(__file__).resolve().parent.parent.parent / "appointments.db"
logger.info(f"Database path: {DB_PATH}")


# ── DB setup ───────────────────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = get_db()

    # Create table with status column
    conn.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id                   TEXT PRIMARY KEY,
            customer_name        TEXT NOT NULL,
            phone                TEXT NOT NULL,
            email                TEXT NOT NULL,
            vehicle_make         TEXT NOT NULL,
            vehicle_model        TEXT NOT NULL,
            vehicle_year         TEXT NOT NULL,
            problem_description  TEXT NOT NULL,
            appointment_date     TEXT NOT NULL,
            appointment_time     TEXT NOT NULL,
            status               TEXT NOT NULL DEFAULT 'pending',
            created_at           TEXT NOT NULL
        )
    """)

    # ── Migrate existing DBs that don't yet have the status column ────────────
    existing_cols = [
        row[1]
        for row in conn.execute("PRAGMA table_info(appointments)").fetchall()
    ]
    if "status" not in existing_cols:
        conn.execute(
            "ALTER TABLE appointments ADD COLUMN status TEXT NOT NULL DEFAULT 'pending'"
        )
        logger.info("Migrated: added 'status' column to existing appointments table")

    conn.commit()
    conn.close()
    logger.info(f"Database initialised at {DB_PATH}")


# ── Available slots ────────────────────────────────────────────────────────────
ALL_SLOTS = [
    "9:00 AM", "10:00 AM", "11:00 AM",
    "12:00 PM",
    "1:00 PM",
]


# ── Store ──────────────────────────────────────────────────────────────────────
class AppointmentStore:

    def get_booked_slots(self, date: str) -> list[str]:
        try:
            conn = get_db()
            rows = conn.execute(
                "SELECT appointment_time FROM appointments WHERE appointment_date = ?",
                (date,)
            ).fetchall()
            conn.close()
            return [r["appointment_time"] for r in rows]
        except Exception as e:
            logger.error(f"get_booked_slots error: {e}")
            return []

    def get_available_slots(self, date: str) -> list[str]:
        booked = self.get_booked_slots(date)
        return [s for s in ALL_SLOTS if s not in booked]

    def create_appointment(self, status: str = "pending", **kwargs) -> dict:
        """
        Save an appointment to the database.

        Args:
            status: "pending"   — call cut early; details saved but call not cleanly finished.
                    "completed" — agent confirmed everything and call ended normally.
                    Defaults to "pending" so a sudden disconnect never loses data.
        """
        appt_id    = str(uuid.uuid4())[:8].upper()
        created_at = datetime.now().isoformat()

        logger.info(f"Saving appointment [{status}]: {kwargs}")

        conn = get_db()
        try:
            conn.execute("""
                INSERT INTO appointments
                    (id, customer_name, phone, email,
                     vehicle_make, vehicle_model, vehicle_year,
                     problem_description,
                     appointment_date, appointment_time,
                     status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                appt_id,
                kwargs["customer_name"],
                kwargs["phone"],
                kwargs["email"],
                kwargs["vehicle_make"],
                kwargs["vehicle_model"],
                kwargs["vehicle_year"],
                kwargs["problem_description"],
                kwargs["appointment_date"],
                kwargs["appointment_time"],
                status,
                created_at,
            ))
            conn.commit()
            logger.info(f"Appointment saved [{status}] — ID: {appt_id}")
        except Exception as e:
            conn.rollback()
            logger.error(f"DB insert failed: {e}")
            raise
        finally:
            conn.close()

        return {"id": appt_id, "status": status, "created_at": created_at, **kwargs}

    def update_status(self, appt_id: str, status: str) -> bool:
        """
        Update the status of an existing appointment.
        Called by the agent when the call ends cleanly (→ "completed")
        or to explicitly mark an early-cut call (→ "pending").
        """
        valid = {"pending", "completed"}
        if status not in valid:
            raise ValueError(f"status must be one of {valid}")
        try:
            conn = get_db()
            cur  = conn.execute(
                "UPDATE appointments SET status = ? WHERE id = ?",
                (status, appt_id)
            )
            conn.commit()
            conn.close()
            if cur.rowcount > 0:
                logger.info(f"Appointment {appt_id} status updated to '{status}'")
                return True
            logger.warning(f"update_status: appointment {appt_id} not found")
            return False
        except Exception as e:
            logger.error(f"update_status error: {e}")
            return False

    def get_all(self) -> list[dict]:
        try:
            conn = get_db()
            rows = conn.execute(
                "SELECT * FROM appointments ORDER BY appointment_date, appointment_time"
            ).fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception as e:
            logger.error(f"get_all error: {e}")
            return []

    def delete(self, appt_id: str) -> bool:
        try:
            conn = get_db()
            cur  = conn.execute("DELETE FROM appointments WHERE id = ?", (appt_id,))
            conn.commit()
            conn.close()
            return cur.rowcount > 0
        except Exception as e:
            logger.error(f"delete error: {e}")
            return False


store = AppointmentStore()


# ── Pydantic models ────────────────────────────────────────────────────────────
class AppointmentIn(BaseModel):
    customer_name:       str
    phone:               str
    email:               str
    vehicle_make:        str
    vehicle_model:       str
    vehicle_year:        str
    problem_description: str
    appointment_date:    str
    appointment_time:    str
    # "pending"   = call cut early (details captured but call not finished)
    # "completed" = call ended normally after agent confirmed everything
    status: Optional[str] = "pending"


class StatusUpdate(BaseModel):
    status: str   # "pending" | "completed"


# ── Router ─────────────────────────────────────────────────────────────────────
router = APIRouter(prefix="/api")


@router.get("/appointments")
def list_appointments():
    appts = store.get_all()
    return {"appointments": appts, "count": len(appts)}


@router.post("/appointments")
def create_appointment(data: AppointmentIn):
    payload = data.model_dump()
    status  = payload.pop("status", "pending") or "pending"

    # Only check slot availability for completed appointments with a real date/time.
    # Pending (early-cutoff) records may have "TBD" values and should always be accepted.
    is_pending = status == "pending"
    has_real_slot = (
        data.appointment_date not in ("", "TBD")
        and data.appointment_time not in ("", "TBD")
    )

    if not is_pending and has_real_slot:
        available = store.get_available_slots(data.appointment_date)
        if data.appointment_time not in available:
            raise HTTPException(
                status_code=400,
                detail=f"Slot '{data.appointment_time}' on {data.appointment_date} is already booked."
            )

    try:
        appt = store.create_appointment(status=status, **payload)
        return {"success": True, "appointment": appt}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save appointment: {str(e)}")


@router.patch("/appointments/{appt_id}/status")
def update_appointment_status(appt_id: str, body: StatusUpdate):
    """
    Called by the agent after the call lifecycle resolves:
      - Call cut early  → PATCH status="pending"  (already default, but explicit)
      - Call completed  → PATCH status="completed"
    """
    if body.status not in ("pending", "completed"):
        raise HTTPException(status_code=400, detail="status must be 'pending' or 'completed'")
    if not store.update_status(appt_id, body.status):
        raise HTTPException(status_code=404, detail="Appointment not found.")
    return {"success": True, "id": appt_id, "status": body.status}


@router.delete("/appointments/{appt_id}")
def delete_appointment(appt_id: str):
    if not store.delete(appt_id):
        raise HTTPException(status_code=404, detail="Appointment not found.")
    return {"success": True}


@router.get("/slots")
def available_slots(date: str):
    return {
        "date":      date,
        "available": store.get_available_slots(date),
        "booked":    store.get_booked_slots(date),
    }


@router.get("/db-info")
def db_info():
    """Debug endpoint — check DB path and record count."""
    appts = store.get_all()
    return {
        "db_path":   str(DB_PATH),
        "db_exists": DB_PATH.exists(),
        "total":     len(appts),
    }

