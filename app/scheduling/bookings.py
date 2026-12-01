import sqlite3

def book_slot(conn, patient_id, slot_id, reason):
    try:
        conn.execute("BEGIN IMMEDIATE")

        slot = conn.execute(
            "SELECT id FROM slots WHERE id = ?",
            (slot_id,),
        ).fetchone()
        if slot is None:
            raise LookupError("No slot with that id.")

        taken = conn.execute(
            """
            SELECT id FROM appointments
            WHERE slot_id = ? AND status = 'booked'
            """,
            (slot_id,),
        ).fetchone()
        if taken is not None:
            raise ValueError("That slot is already booked.")

        cursor = conn.execute(
            """
            INSERT INTO appointments (patient_id, slot_id, reason)
            VALUES (?, ?, ?)
            """,
            (patient_id, slot_id, reason),
        )
        conn.commit()
        return cursor.lastrowid
    except Exception:
        conn.rollback()
        raise
    
    
def cancel_appointment(conn, appointment_id, patient_id, cancel_reason):
    try:
        conn.execute("BEGIN IMMEDIATE")
        appointment = conn.execute(
            """ 
            SELECT id, patient_id, status
            FROM appointments
            WHERE id = ?
            """,
            (appointment_id,),
        ).fetchone()
        if appointment is None:
            raise LookupError("No appointment with that id.")

        if appointment["patient_id"] != patient_id:
            raise ValueError("That appointment belongs to a different patient.")

        if appointment["status"] != "booked":
            raise ValueError("That appointment is not booked.")

        conn.execute(
        """
        UPDATE appointments
        SET status = 'cancelled',
            cancel_reason = ?,
            cancelled_at = datetime('now')
        WHERE id = ?
        """,
        (cancel_reason, appointment_id),
        ).fetchone()
        conn.commit()
        return appointment_id
    except Exception:
        conn.rollback()
        raise
    
    
def reschedule_appointment(conn, appointment_id, patient_id, new_slot_id):
    try:
        conn.execute("BEGIN IMMEDIATE")

        appointment = conn.execute(
            """
            SELECT id, patient_id, slot_id, reason, status
            FROM appointments
            WHERE id = ?
            """,
            (appointment_id,),
        ).fetchone()
        if appointment is None:
            raise LookupError("No appointment with that id.")
        if appointment["patient_id"] != patient_id:
            raise ValueError("That appointment belongs to a different patient.")
        if appointment["status"] != "booked":
            raise ValueError("That appointment is not booked.")

        slot = conn.execute(
            "SELECT id FROM slots WHERE id = ?",
            (new_slot_id,),
        ).fetchone()
        if slot is None:
            raise LookupError("No slot with that id.")

        taken = conn.execute(
            """
            SELECT id FROM appointments
            WHERE slot_id = ? AND status = 'booked'
            """,
            (new_slot_id,),
        ).fetchone()
        if taken is not None:
            raise ValueError("That slot is already booked.")

        cursor = conn.execute(
            """
            INSERT INTO appointments (patient_id, slot_id, reason, rescheduled_from)
            VALUES (?, ?, ?, ?)
            """,
            (patient_id, new_slot_id, appointment["reason"], appointment_id),
        )
        new_appointment_id = cursor.lastrowid

        conn.execute(
            """
            UPDATE appointments
            SET status = 'cancelled',
                cancel_reason = 'rescheduled',
                cancelled_at = datetime('now')
            WHERE id = ?
            """,
            (appointment_id,),
        )
        conn.commit()
        return new_appointment_id
    except Exception:
        conn.rollback()
        raise