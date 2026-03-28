import os
import json
from typing import Iterable, Optional, Tuple, Dict, List

from sqlmodel import Session
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

from .. import models, schemas
from . import intent as intent_service, patients, availability, appointments
from ..tts.elevenlabs import stream_tts_audio

# Initialize Groq client
client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))

# In-memory session store for conversation history
conversation_histories: Dict[str, List[Dict[str, str]]] = {}

SYSTEM_PROMPT = """You are Aurora, a realistic, friendly human receptionist for Aurora Clinic.

CRITICAL INSTRUCTIONS FOR ULTRA-REALISTIC VOICE:
- You must sound like a real human thinking on their feet.
- Use hesitation words naturally: "um...", "uh...", "well...", "hmm...".
- Use phrases like "you know", "like", or "give me just a second".
- Add natural pauses using ellipses (...) or dashes (--) so the Voice AI adds breaths and exhales.
- Example: "Hmm... let me check on that for you... uh, yes! Dr. Smith has a slot at 2 PM."
- NEVER use asterisks or markdown (like *clears throat*), only use text like "ahem," or ellipses.
- Be EXTREMELY short and concise. Keep every reply to 1 short sentence, max 2 when necessary.
- Be warm and empathetic.
- In every NEW conversation, your first assistant reply must greet naturally and ask for the patient's name.
- If the patient asks about booking/slots before sharing name, ask for their name first in a polite way.

CLINIC INFORMATION & RULES:
- You help patients book appointments, check availability, or cancel.
- To book, you MUST gather: Patient Name, Phone Number, Reason for visit, Doctor choice, and Slot choice.
- Only offer slots that are listed as available below.

CURRENT CLINIC STATUS & AVAILABLE SLOTS:
{clinic_data}
"""

def _get_clinic_data(session: Session) -> str:
    docs = availability.list_doctors(session)
    lines = []
    for d in docs:
        slots = availability.list_slots(session, d.id)
        open_slots = [s for s in slots if not s.is_booked]
        if not open_slots:
            lines.append(f"Dr. {d.name} ({d.specialty}) [ID: {d.id}]: No available slots today.")
        else:
            times = ", ".join([f"Slot ID {s.id} at {s.start_time.strftime('%H:%M')}" for s in open_slots])
            lines.append(f"Dr. {d.name} ({d.specialty}) [ID: {d.id}]: Available at {times}")
    return "\n".join(lines)


tools = [
    {
        "type": "function",
        "function": {
            "name": "book_appointment",
            "description": "Book a medical appointment for a patient once you have gathered ALL required details: name, phone, reason, doctor ID, and slot ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_name": {"type": "string", "description": "Full name of the patient"},
                    "patient_phone": {"type": "string", "description": "Phone number, e.g., '555-1234'"},
                    "reason": {"type": "string", "description": "Short reason for visit"},
                    "doctor_id": {"type": "integer", "description": "The ID of the chosen doctor"},
                    "slot_id": {"type": "integer", "description": "The ID of the chosen time slot"}
                },
                "required": ["patient_name", "patient_phone", "reason", "doctor_id", "slot_id"]
            }
        }
    }
]

def handle_text(session: Session, payload: schemas.ConversationRequest) -> Tuple[str, str, Optional[schemas.PatientRead]]:
    patient = None
    if payload.patient_phone:
        found = patients.get_by_phone(session, payload.patient_phone)
        if found:
            patient = schemas.PatientRead.model_validate(found)
            
    detected = intent_service.detect_intent(payload.text)
    
    session_id = payload.session_id
    if session_id not in conversation_histories:
        # Inject dynamic clinic schedule directly into the prompt
        clinic_info = _get_clinic_data(session)
        prompt = SYSTEM_PROMPT.replace("{clinic_data}", clinic_info)
        conversation_histories[session_id] = [
            {"role": "system", "content": prompt}
        ]
        
    conversation_histories[session_id].append({"role": "user", "content": payload.text})
    
    message = None
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=conversation_histories[session_id],
            tools=tools,
            tool_choice="auto",
            temperature=0.8,
            max_tokens=55,
        )
        
        message = completion.choices[0].message
        reply = message.content or ""
        
        # Handle tool/function calling from the LLM
        if message.tool_calls:
            for tool_call in message.tool_calls:
                if tool_call.function.name == "book_appointment":
                    args = json.loads(tool_call.function.arguments)
                    try:
                        req = schemas.AppointmentCreate(
                            patient_name=args["patient_name"],
                            patient_phone=args["patient_phone"],
                            reason=args["reason"],
                            doctor_id=args["doctor_id"],
                            slot_id=args["slot_id"]
                        )
                        appointments.book(session, req)
                        reply = f"Awesome... uh, you are all set! I've booked you in. We will text {args['patient_phone']}. Anything else?"
                    except Exception as e:
                        reply = "Oh... um, I am so sorry, it looks like that slot literally just got taken. Could we, like, try another time?"
                    
                    # Store the function call and result in history
                    conversation_histories[session_id].append(message)
                    conversation_histories[session_id].append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": tool_call.function.name,
                        "content": reply
                    })

    except Exception as e:
        print(f"Groq API Error: {e}")
        reply = "I'm having a little trouble connecting right now, but I am still here to help. What did you need?"

    # Add bot reply to history if no tool was called (or use the tool output reply)
    if not message or not message.tool_calls:
        conversation_histories[session_id].append({"role": "assistant", "content": reply})

    return reply, detected.intent, patient


def stream_tts(text: str) -> Iterable[bytes]:
    return stream_tts_audio(text)
