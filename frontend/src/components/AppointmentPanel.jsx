import React, { useMemo, useState } from 'react';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

export default function AppointmentPanel({ doctors, appointments, patient, onRefresh }) {
  const [selectedDoctor, setSelectedDoctor] = useState(null);
  const [slots, setSlots] = useState([]);
  const [loadingSlots, setLoadingSlots] = useState(false);
  const [booking, setBooking] = useState(false);

  const loadSlots = (doctorId) => {
    setSelectedDoctor(doctorId);
    setLoadingSlots(true);
    fetch(`${API_BASE}/doctors/${doctorId}/slots`)
      .then((r) => r.json())
      .then(setSlots)
      .finally(() => setLoadingSlots(false));
  };

  const book = (slotId) => {
    if (!patient) {
      alert('Please talk to the agent so we can capture your name/phone first.');
      return;
    }
    const doctorId = selectedDoctor;
    setBooking(true);
    fetch(`${API_BASE}/appointments`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        patient_phone: patient.phone,
        patient_name: patient.name,
        doctor_id: doctorId,
        slot_id: slotId,
      }),
    })
      .then((r) => {
        if (!r.ok) throw new Error('Booking failed');
        return r.json();
      })
      .then(() => onRefresh())
      .catch(() => alert('Booking failed (maybe already taken).'))
      .finally(() => setBooking(false));
  };

  return (
    <div className="summary">
      <div style={{ fontWeight: 600 }}>Appointments</div>
      {patient ? (
        <div className="summary-row"><span>Patient</span><span>{patient.name} ({patient.phone})</span></div>
      ) : (
        <div className="summary-row" style={{ color: '#f97316' }}>Talk to the agent to capture your info.</div>
      )}

      <div style={{ marginTop: 8 }}>
        <div style={{ color: '#94a3b8', marginBottom: 6 }}>Pick a doctor</div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          {doctors.map((d) => (
            <button
              key={d.id}
              style={{ opacity: selectedDoctor === d.id ? 1 : 0.8 }}
              onClick={() => loadSlots(d.id)}
            >
              {d.name}
            </button>
          ))}
        </div>
      </div>

      {loadingSlots && <div className="summary-row">Loading slots...</div>}

      {slots.length > 0 && (
        <div style={{ marginTop: 10 }}>
          <div style={{ color: '#94a3b8', marginBottom: 6 }}>Available slots</div>
          <div style={{ display: 'grid', gap: 8 }}>
            {slots.map((s) => (
              <div key={s.id} className="summary-row">
                <span>{new Date(s.start_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                <span>
                  {s.is_booked ? (
                    <span style={{ color: '#f87171' }}>Booked</span>
                  ) : (
                    <button disabled={booking} onClick={() => book(s.id)}>Book</button>
                  )}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div style={{ marginTop: 12 }}>
        <div style={{ color: '#94a3b8', marginBottom: 4 }}>Your bookings</div>
        <div className="summary-row" style={{ fontWeight: 600 }}>
          <span>ID</span><span>Status</span>
        </div>
        {appointments?.map((a) => (
          <div key={a.id} className="summary-row">
            <span>#{a.id}</span>
            <span>{a.status}</span>
          </div>
        ))}
        {(!appointments || appointments.length === 0) && <div className="summary-row">None yet</div>}
      </div>
    </div>
  );
}
