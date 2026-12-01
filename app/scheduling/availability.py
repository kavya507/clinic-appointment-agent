def free_slots(conn):
    rows = conn.execute(
        """
        SELECT slots.id, providers.name, slots.start_time, slots.end_time
        FROM slots
        JOIN providers ON providers.id = slots.provider_id
        LEFT JOIN appointments
          ON appointments.slot_id = slots.id
         AND appointments.status = 'booked'
        WHERE appointments.id IS NULL
        ORDER BY providers.name, slots.start_time
        """
    ).fetchall()
    
    return [{
            "slot_id": row["id"],
            "provider": row["name"],
            "start": row["start_time"],
            "end": row["end_time"],
        }
        for row in rows
    ]