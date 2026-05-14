

# """
# MechServe Voice Agent — Groq STT + LLM, Cartesia TTS
# Run: python run_agent.py dev
# """
# import os
# import logging
# from datetime import datetime, timedelta
# from zoneinfo import ZoneInfo

# from dotenv import load_dotenv
# load_dotenv()

# from livekit import agents
# from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool

# # ── Plugin imports MUST be at top level (main thread) ─────────────────────────
# from livekit.plugins import silero

# from livekit.plugins import cartesia
# from livekit.plugins.groq import LLM as GroqLLM, STT as GroqSTT

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
# )
# logger = logging.getLogger("mechserve.agent")

# TIMEZONE   = ZoneInfo(os.getenv("BUSINESS_TIMEZONE", "Asia/Kolkata"))
# OPEN_HOUR  = int(os.getenv("BUSINESS_OPEN_HOUR",  "9"))
# CLOSE_HOUR = int(os.getenv("BUSINESS_CLOSE_HOUR", "10"))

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

# # ── DB ─────────────────────────────────────────────────────────────────────────
# from backend.api.appointments import store, init_db
# init_db()


# # ── Helpers ────────────────────────────────────────────────────────────────────
# def is_business_hours() -> bool:
#     now = datetime.now(TIMEZONE)
#     return now.weekday() < 6 and OPEN_HOUR <= now.hour < CLOSE_HOUR


# # ── System prompt ──────────────────────────────────────────────────────────────
# SYSTEM_PROMPT = """You are MechBot, the virtual assistant for MechServe Auto Care.

# Your ONLY job is to collect customer details and book a service appointment.

# Collect information in this exact order:
# 1. Full name
# 2. Phone number
# 3. Email address
# 4. Vehicle make (example: Toyota, Honda, Maruti)
# 5. Vehicle model (example: Innova, City, Swift)
# 6. Vehicle year
# 7. Problem description
# 8. Preferred appointment date
# 9. Preferred time slot

# # Available time slots:
# # Morning: 9:00 AM, 10:00 AM, 11:00 AM
# # Midday: 12:00 PM
# # Afternoon: 1:00 PM, 2:00 PM, 3:00 PM, 4:00 PM
# Available time slots:
# Morning: 9:00 AM, 10:00 AM, 11:00 AM
# Midday: 12:00 PM
# Afternoon: 1:00 PM

# Important rules:
# - Ask one question at a time
# - Always check slot availability before confirming a time
# - Summarize all details and get customer confirmation before saving
# - Keep all responses short and clear — this is a voice call
# - Be warm, polite, and professional
# - Never use bullet points, numbers, or markdown in your spoken responses
# - For any pricing questions, say a quote will be provided after vehicle assessment
# - If customer is unsure about date, suggest the next available business day

# When the customer seems to be ending the call prematurely (they sound like they need to go, or there's interruption), use the save_pending_appointment tool with whatever details you have collected so far. This ensures we don't lose their information.
# """


# # ── Agent ──────────────────────────────────────────────────────────────────────
# class MechServeAgent(Agent):
#     def __init__(self):
#         super().__init__(instructions=SYSTEM_PROMPT)

#     @function_tool
#     async def check_available_slots(self, date: str) -> str:
#         """
#         Check which appointment time slots are available for a given date.
#         Args:
#             date: Date in YYYY-MM-DD format (example: 2026-05-13)
#         """
#         try:
#             available = store.get_available_slots(date)
#             booked    = store.get_booked_slots(date)
#             if not available:
#                 return (
#                     f"No slots available on {date}. All slots are fully booked. "
#                     "Please suggest the next available business day."
#                 )
#             return (
#                 f"Available slots on {date}: {', '.join(available)}. "
#                 f"Already booked: {', '.join(booked) if booked else 'none'}."
#             )
#         except Exception as e:
#             logger.error(f"check_available_slots error: {e}")
#             return "Unable to check slots right now. Please proceed with the customer's preferred time."

#     @function_tool
#     async def get_next_business_days(self) -> str:
#         """Get the next 3 available business days for scheduling an appointment."""
#         today = datetime.now(TIMEZONE)
#         days  = []
#         check = today + timedelta(days=1)
#         while len(days) < 3:
#             if check.weekday() < 6:
#                 days.append(check.strftime("%Y-%m-%d (%A, %B %d)"))
#             check += timedelta(days=1)
#         return "Next available business days: " + ", ".join(days)

#     @function_tool
#     async def save_appointment(
#         self,
#         customer_name: str,
#         phone: str,
#         email: str,
#         vehicle_make: str,
#         vehicle_model: str,
#         vehicle_year: str,
#         problem_description: str,
#         appointment_date: str,
#         appointment_time: str,
#     ) -> str:
#         """
#         Save the confirmed appointment to the database.
#         Call this ONLY after the customer has confirmed all their details.

#         Args:
#             customer_name:        Customer full name
#             phone:                Customer phone number
#             email:                Customer email address
#             vehicle_make:         Car brand (example: Toyota)
#             vehicle_model:        Car model (example: Innova)
#             vehicle_year:         Year of manufacture (example: 2021)
#             problem_description:  Issue the customer is facing
#             appointment_date:     Date in YYYY-MM-DD format
#             appointment_time:     Time slot (example: 10:00 AM)
#         """
#         try:
#             appt = store.create_appointment(
#                 customer_name=customer_name,
#                 phone=phone,
#                 email=email,
#                 vehicle_make=vehicle_make,
#                 vehicle_model=vehicle_model,
#                 vehicle_year=vehicle_year,
#                 problem_description=problem_description,
#                 appointment_date=appointment_date,
#                 appointment_time=appointment_time,
#                 status="completed",
#             )
#             logger.info(f"✅ Appointment saved: ID={appt['id']} | {customer_name} | {appointment_date} {appointment_time}")
#             return (
#                 f"Appointment confirmed successfully! "
#                 f"Booking ID is {appt['id']}. "
#                 f"{customer_name} is booked for {appointment_date} at {appointment_time}. "
#                 f"Our team will be ready for you."
#             )
#         except Exception as e:
#             logger.error(f"save_appointment error: {e}")
#             return (
#                 "I have noted all your details. "
#                 "Our team will call you back shortly to confirm the appointment."
#             )

#     @function_tool
#     async def save_pending_appointment(
#         self,
#         customer_name: str = "",
#         phone: str = "",
#         email: str = "",
#         vehicle_make: str = "",
#         vehicle_model: str = "",
#         vehicle_year: str = "",
#         problem_description: str = "",
#         appointment_date: str = "",
#         appointment_time: str = "",
#     ) -> str:
#         """
#         Save partial appointment details when the call is interrupted.
        
#         Args:
#             customer_name:        Customer full name (optional)
#             phone:                Customer phone number (optional)
#             email:                Customer email address (optional)
#             vehicle_make:         Car brand (optional)
#             vehicle_model:        Car model (optional)
#             vehicle_year:         Year of manufacture (optional)
#             problem_description:  Issue the customer is facing (optional)
#             appointment_date:     Date in YYYY-MM-DD format (optional)
#             appointment_time:     Time slot (optional)
#         """
#         try:
#             appt = store.create_appointment(
#                 customer_name=customer_name or "Unknown",
#                 phone=phone or "N/A",
#                 email=email or "N/A",
#                 vehicle_make=vehicle_make or "N/A",
#                 vehicle_model=vehicle_model or "N/A",
#                 vehicle_year=vehicle_year or "N/A",
#                 problem_description=problem_description or "N/A",
#                 appointment_date=appointment_date or "TBD",
#                 appointment_time=appointment_time or "TBD",
#                 status="pending",
#             )
#             logger.info(f"💾 Pending appointment saved: ID={appt['id']}")
#             return f"Saved as pending appointment with ID {appt['id']}. Our team will follow up."
#         except Exception as e:
#             logger.error(f"save_pending_appointment error: {e}")
#             return "Unable to save appointment. Our team will call you back."


# # ── Entrypoint ─────────────────────────────────────────────────────────────────
# async def entrypoint(ctx: agents.JobContext):
#     logger.info(f"Agent session starting — room: {ctx.room.name}")
#     await ctx.connect()

#     session = AgentSession(
#         vad=silero.VAD.load(),
#         stt=GroqSTT(model="whisper-large-v3-turbo"),
#         llm=GroqLLM(model="llama-3.3-70b-versatile"),
#         # llm=GroqLLM(model="llama-3.1-8b-instant"),
#         tts=cartesia.TTS(voice="79a125e8-cd45-4c13-8a67-188112f4dd22"),  # Cartesia TTS
#     )

#     await session.start(
#         room=ctx.room,
#         agent=MechServeAgent(),
#         room_input_options=RoomInputOptions(),
#     )

#     # Greeting based on time of day
#     now  = datetime.now(TIMEZONE)
#     hour = now.hour
#     if hour < 12:
#         time_greet = "Good morning"
#     elif hour < 17:
#         time_greet = "Good afternoon"
#     else:
#         time_greet = "Good evening"

#     if is_business_hours():
#         greeting = (
#             f"{time_greet}! Thank you for calling MechServe Auto Care. "
#             "Our service team is available right now. "
#             "I am MechBot, your virtual assistant. "
#             "How can I help you today?"
#         )
#     else:
#         greeting = (
#             f"{time_greet}! Thank you for calling MechServe Auto Care. "
#             "Our service station is currently closed. "
#             "We are open Monday to Saturday, 9 AM to 5 PM. "
#             "I am MechBot, your after-hours assistant. "
#             "I can help you book a service appointment right now. "
#             "May I have your full name please?"
#         )

#     await session.generate_reply(instructions=greeting)
#     logger.info("Agent greeting sent. Session active.")


# if __name__ == "__main__":
#     agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))

# """
# MechServe Voice Agent
# Run: python run_agent.py dev
# """
# import os
# import logging
# from datetime import datetime, timedelta
# from zoneinfo import ZoneInfo

# from dotenv import load_dotenv
# load_dotenv()

# from livekit import agents
# from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool
# from livekit.plugins import silero, deepgram

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
# )
# logger = logging.getLogger("mechserve.agent")

# TIMEZONE = ZoneInfo(os.getenv("BUSINESS_TIMEZONE", "Asia/Kolkata"))
# OPEN_HOUR = int(os.getenv("BUSINESS_OPEN_HOUR", "9"))
# CLOSE_HOUR = int(os.getenv("BUSINESS_CLOSE_HOUR", "10"))

# # ALL_SLOTS = [
# #     "9:00 AM", "10:00 AM", "11:00 AM",
# #     "12:00 PM",
# #     "1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM",
# # ]
# ALL_SLOTS = [
#     "9:00 AM", "10:00 AM", 
# ]
# # ── Import DB store directly ───────────────────────────────────────────────────
# from backend.api.appointments import store, init_db
# init_db()


# def is_business_hours() -> bool:
#     now = datetime.now(TIMEZONE)
#     return now.weekday() < 6 and OPEN_HOUR <= now.hour < CLOSE_HOUR


# # def get_llm():
# #     """Return LLM based on environment config."""
# #     provider = os.getenv("LLM_PROVIDER", "openai").lower()

# #     if provider == "gemini":
# #         from livekit.plugins import google
# #         return google.LLM(model="gemini-2.0-flash")

# #     if provider == "ollama":
# #         from livekit.plugins import openai as lk_openai
# #         return lk_openai.LLM(
# #             model=os.getenv("OLLAMA_MODEL", "llama3.2"),
# #             base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
# #             api_key="ollama",
# #         )

# #     # Default: OpenAI
# #     from livekit.plugins import openai as lk_openai
# #     return lk_openai.LLM(model="gpt-4o-mini")
# def get_llm():
#     provider = os.getenv("LLM_PROVIDER", "groq").lower()

#     if provider == "groq":
#         from livekit.plugins import groq
#         return groq.LLM(model="llama-3.3-70b-versatile")

#     if provider == "gemini":
#         from livekit.plugins import google
#         return google.LLM(model="gemini-2.0-flash")

#     if provider == "ollama":
#         from livekit.plugins import openai as lk_openai
#         return lk_openai.LLM(
#             model=os.getenv("OLLAMA_MODEL", "llama3.2"),
#             base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
#             api_key="ollama",
#         )

#     from livekit.plugins import openai as lk_openai
#     return lk_openai.LLM(model="gpt-4o-mini")

# def get_tts():
#     """Return TTS based on available keys."""
#     if os.getenv("CARTESIA_API_KEY"):
#         from livekit.plugins import cartesia
#         return cartesia.TTS(voice="79a125e8-cd45-4c13-8a67-188112f4dd22")
#     from livekit.plugins import openai as lk_openai
#     return lk_openai.TTS(voice="alloy")


# SYSTEM_PROMPT = """You are MechBot, the after-hours virtual assistant for MechServe Auto Care.

# Your ONLY job: collect customer details and book a service appointment.

# ## Collect in this order:
# 1. Full name
# 2. Phone number
# 3. Email address
# 4. Vehicle make (e.g. Toyota, Honda)
# 5. Vehicle model (e.g. Camry, Civic)
# 6. Vehicle year
# 7. Problem description
# 8. Preferred date (suggest next business day if unsure)
# 9. Preferred time slot

# ## Available time slots:
# ## Morning: 9:00 AM, 10:00 AM, 11:00 AM
# ## Midday: 12:00 PM
# ## Afternoon: 1:00 PM, 2:00 PM, 3:00 PM, 4:00 PM
#   Morning: 9:00 AM, 10:00 AM,

# ## Rules:
# - Always check slot availability before confirming
# - Summarize all details and get confirmation before saving
# - Keep responses short — this is a voice call
# - Be warm and professional
# - Never use bullet points or markdown in speech
# - For pricing questions: say a quote will be given after assessment
# """


# class MechServeAgent(Agent):
#     def __init__(self):
#         super().__init__(instructions=SYSTEM_PROMPT)

#     @function_tool
#     async def check_available_slots(self, date: str) -> str:
#         """
#         Check which appointment slots are available for a given date.
#         Args:
#             date: Date in YYYY-MM-DD format
#         """
#         try:
#             available = store.get_available_slots(date)
#             booked = store.get_booked_slots(date)
#             if not available:
#                 return f"No slots available on {date}. All slots are booked. Please suggest the next day."
#             return (
#                 f"Available slots on {date}: {', '.join(available)}. "
#                 f"Booked: {', '.join(booked) if booked else 'none'}."
#             )
#         except Exception as e:
#             logger.error(f"check_available_slots error: {e}")
#             return "Unable to check slots right now. Please proceed with the customer's preferred time."

#     @function_tool
#     async def get_next_business_days(self) -> str:
#         """Get the next 3 available business days for scheduling."""
#         today = datetime.now(TIMEZONE)
#         days = []
#         check = today + timedelta(days=1)
#         while len(days) < 3:
#             if check.weekday() < 6:  # Mon-Sat
#                 days.append(check.strftime("%Y-%m-%d (%A, %B %d)"))
#             check += timedelta(days=1)
#         return "Next available business days: " + ", ".join(days)

#     @function_tool
#     async def save_appointment(
#         self,
#         customer_name: str,
#         phone: str,
#         email: str,
#         vehicle_make: str,
#         vehicle_model: str,
#         vehicle_year: str,
#         problem_description: str,
#         appointment_date: str,
#         appointment_time: str,
#     ) -> str:
#         """
#         Save the confirmed appointment. Call ONLY after customer confirms all details.
#         Args:
#             customer_name: Customer's full name
#             phone: Phone number
#             email: Email address
#             vehicle_make: Car brand (e.g. Toyota)
#             vehicle_model: Car model (e.g. Camry)
#             vehicle_year: Year of manufacture
#             problem_description: Issue the customer is facing
#             appointment_date: Date in YYYY-MM-DD format
#             appointment_time: Time slot (e.g. 10:00 AM)
#         """
#         try:
#             appt = store.create_appointment(
#                 customer_name=customer_name,
#                 phone=phone,
#                 email=email,
#                 vehicle_make=vehicle_make,
#                 vehicle_model=vehicle_model,
#                 vehicle_year=vehicle_year,
#                 problem_description=problem_description,
#                 appointment_date=appointment_date,
#                 appointment_time=appointment_time,
#             )
#             logger.info(f"Appointment saved: {appt['id']}")
#             return (
#                 f"Appointment confirmed! Booking ID: {appt['id']}. "
#                 f"{customer_name} booked for {appointment_date} at {appointment_time}."
#             )
#         except Exception as e:
#             logger.error(f"save_appointment error: {e}")
#             return (
#                 "Your details have been noted. "
#                 "Our team will call you to confirm the appointment."
#             )


# async def entrypoint(ctx: agents.JobContext):
#     logger.info(f"Agent session starting — room: {ctx.room.name}")
#     await ctx.connect()

#     session = AgentSession(
#         vad=silero.VAD.load(),
#         stt=deepgram.STT(model="nova-2", language="en-IN"),
#         llm=get_llm(),
#         tts=get_tts(),
#     )

#     await session.start(
#         room=ctx.room,
#         agent=MechServeAgent(),
#         room_input_options=RoomInputOptions(),
#     )

#     now = datetime.now(TIMEZONE)
#     hour = now.hour
#     time_greet = "Good morning" if hour < 12 else "Good afternoon" if hour < 10 else "Good evening"

#     if is_business_hours():
#         greeting = (
#             f"{time_greet}! Thank you for calling MechServe Auto Care. "
#             "Our team is available right now. I'm MechBot, your virtual assistant. "
#             "How can I help you today?"
#         )
#     else:
#         greeting = (
#             f"{time_greet}! Thank you for calling MechServe Auto Care. "
#             "Our service station is currently closed — we're open Monday to Saturday, 9 AM to 5 PM. "
#             "I'm MechBot, your after-hours assistant. "
#             "I can help you book an appointment for tomorrow. "
#             "May I have your full name please?"
#         )

#     await session.generate_reply(instructions=greeting)
#     logger.info("Agent greeting sent. Session active.")


# if __name__ == "__main__":
#     agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
# """
# MechServe Voice Agent — Groq STT + LLM, Cartesia TTS
# Run: python run_agent.py dev
# """
# import os
# import logging
# from datetime import datetime, timedelta
# from zoneinfo import ZoneInfo

# from dotenv import load_dotenv
# load_dotenv()

# from livekit import agents
# from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool
# from livekit.plugins import silero

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
# )
# logger = logging.getLogger("mechserve.agent")

# TIMEZONE = ZoneInfo(os.getenv("BUSINESS_TIMEZONE", "Asia/Kolkata"))
# OPEN_HOUR  = int(os.getenv("BUSINESS_OPEN_HOUR",  "9"))
# CLOSE_HOUR = int(os.getenv("BUSINESS_CLOSE_HOUR", "17"))

# ALL_SLOTS = [
#     "9:00 AM", "10:00 AM", "11:00 AM",
#     "12:00 PM",
#     "1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM",
# ]

# # ── DB ────────────────────────────────────────────────────────────────────────
# from backend.api.appointments import store, init_db
# init_db()


# # ── Helpers ───────────────────────────────────────────────────────────────────
# def is_business_hours() -> bool:
#     now = datetime.now(TIMEZONE)
#     return now.weekday() < 6 and OPEN_HOUR <= now.hour < CLOSE_HOUR


# def get_stt():
#     """Groq Whisper STT — fast & free tier."""
#     from livekit.plugins.groq import STT
#     return STT(model="whisper-large-v3-turbo")


# def get_llm():
#     """Groq LLM — llama-3.3-70b-versatile."""
#     from livekit.plugins.groq import LLM
#     return LLM(model="llama-3.3-70b-versatile")


# def get_tts():
#     """Cartesia TTS — free tier."""
#     cartesia_key = os.getenv("CARTESIA_API_KEY")
#     if cartesia_key:
#         from livekit.plugins import cartesia
#         return cartesia.TTS(voice="79a125e8-cd45-4c13-8a67-188112f4dd22")
#     # Fallback: OpenAI TTS (if key available)
#     from livekit.plugins import openai as lk_openai
#     return lk_openai.TTS(voice="alloy")


# # ── System prompt ─────────────────────────────────────────────────────────────
# SYSTEM_PROMPT = """You are MechBot, the virtual assistant for MechServe Auto Care.

# Your ONLY job is to collect customer details and book a service appointment.

# Collect information in this exact order:
# 1. Full name
# 2. Phone number
# 3. Email address
# 4. Vehicle make (example: Toyota, Honda, Maruti)
# 5. Vehicle model (example: Innova, City, Swift)
# 6. Vehicle year
# 7. Problem description
# 8. Preferred appointment date
# 9. Preferred time slot

# Available time slots:
# Morning: 9:00 AM, 10:00 AM, 11:00 AM
# Midday: 12:00 PM
# Afternoon: 1:00 PM, 2:00 PM, 3:00 PM, 4:00 PM

# Important rules:
# - Ask one question at a time
# - Always check slot availability before confirming a time
# - Summarize all details and get customer confirmation before saving
# - Keep all responses short and clear — this is a voice call
# - Be warm, polite, and professional
# - Never use bullet points, numbers, or markdown in your spoken responses
# - For any pricing questions, say a quote will be provided after vehicle assessment
# - If customer is unsure about date, suggest the next available business day
# """


# # ── Agent ─────────────────────────────────────────────────────────────────────
# class MechServeAgent(Agent):
#     def __init__(self):
#         super().__init__(instructions=SYSTEM_PROMPT)

#     @function_tool
#     async def check_available_slots(self, date: str) -> str:
#         """
#         Check which appointment time slots are available for a given date.
#         Args:
#             date: Date in YYYY-MM-DD format (example: 2026-05-13)
#         """
#         try:
#             available = store.get_available_slots(date)
#             booked    = store.get_booked_slots(date)
#             if not available:
#                 return (
#                     f"No slots available on {date}. All slots are fully booked. "
#                     "Please suggest the next available business day."
#                 )
#             return (
#                 f"Available slots on {date}: {', '.join(available)}. "
#                 f"Already booked: {', '.join(booked) if booked else 'none'}."
#             )
#         except Exception as e:
#             logger.error(f"check_available_slots error: {e}")
#             return "Unable to check slots right now. Please proceed with the customer's preferred time."

#     @function_tool
#     async def get_next_business_days(self) -> str:
#         """Get the next 3 available business days for scheduling an appointment."""
#         today = datetime.now(TIMEZONE)
#         days  = []
#         check = today + timedelta(days=1)
#         while len(days) < 3:
#             if check.weekday() < 6:  # Monday=0 … Saturday=5
#                 days.append(check.strftime("%Y-%m-%d (%A, %B %d)"))
#             check += timedelta(days=1)
#         return "Next available business days: " + ", ".join(days)

#     @function_tool
#     async def save_appointment(
#         self,
#         customer_name: str,
#         phone: str,
#         email: str,
#         vehicle_make: str,
#         vehicle_model: str,
#         vehicle_year: str,
#         problem_description: str,
#         appointment_date: str,
#         appointment_time: str,
#     ) -> str:
#         """
#         Save the confirmed appointment to the database.
#         Call this ONLY after the customer has confirmed all their details.

#         Args:
#             customer_name:        Customer full name
#             phone:                Customer phone number
#             email:                Customer email address
#             vehicle_make:         Car brand (example: Toyota)
#             vehicle_model:        Car model (example: Innova)
#             vehicle_year:         Year of manufacture (example: 2021)
#             problem_description:  Issue the customer is facing
#             appointment_date:     Date in YYYY-MM-DD format
#             appointment_time:     Time slot (example: 10:00 AM)
#         """
#         try:
#             appt = store.create_appointment(
#                 customer_name=customer_name,
#                 phone=phone,
#                 email=email,
#                 vehicle_make=vehicle_make,
#                 vehicle_model=vehicle_model,
#                 vehicle_year=vehicle_year,
#                 problem_description=problem_description,
#                 appointment_date=appointment_date,
#                 appointment_time=appointment_time,
#             )
#             logger.info(f"✅ Appointment saved: ID={appt['id']} | {customer_name} | {appointment_date} {appointment_time}")
#             return (
#                 f"Appointment confirmed successfully! "
#                 f"Booking ID is {appt['id']}. "
#                 f"{customer_name} is booked for {appointment_date} at {appointment_time}. "
#                 f"Our team will be ready for you."
#             )
#         except Exception as e:
#             logger.error(f"save_appointment error: {e}")
#             return (
#                 "I have noted all your details. "
#                 "Our team will call you back shortly to confirm the appointment."
#             )


# # ── Entrypoint ────────────────────────────────────────────────────────────────
# async def entrypoint(ctx: agents.JobContext):
#     logger.info(f"Agent session starting — room: {ctx.room.name}")
#     await ctx.connect()

#     session = AgentSession(
#         vad=silero.VAD.load(),
#         stt=get_stt(),   # Groq Whisper
#         llm=get_llm(),   # Groq Llama
#         tts=get_tts(),   # Cartesia
#     )

#     await session.start(
#         room=ctx.room,
#         agent=MechServeAgent(),
#         room_input_options=RoomInputOptions(),
#     )

#     # Greeting based on time of day
#     now   = datetime.now(TIMEZONE)
#     hour  = now.hour
#     if hour < 12:
#         time_greet = "Good morning"
#     elif hour < 17:
#         time_greet = "Good afternoon"
#     else:
#         time_greet = "Good evening"

#     if is_business_hours():
#         greeting = (
#             f"{time_greet}! Thank you for calling MechServe Auto Care. "
#             "Our service team is available right now. "
#             "I am MechBot, your virtual assistant. "
#             "How can I help you today?"
#         )
#     else:
#         greeting = (
#             f"{time_greet}! Thank you for calling MechServe Auto Care. "
#             "Our service station is currently closed. "
#             "We are open Monday to Saturday, 9 AM to 5 PM. "
#             "I am MechBot, your after-hours assistant. "
#             "I can help you book a service appointment right now. "
#             "May I have your full name please?"
#         )

#     await session.generate_reply(instructions=greeting)
#     logger.info("Agent greeting sent. Session active.")


# if __name__ == "__main__":
#     agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))

# """
# MechServe Voice Agent
# Run: python run_agent.py dev
# """
# import os
# import logging
# from datetime import datetime, timedelta
# from zoneinfo import ZoneInfo

# from dotenv import load_dotenv
# load_dotenv()

# from livekit import agents
# from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool
# from livekit.plugins import silero, deepgram

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
# )
# logger = logging.getLogger("mechserve.agent")

# TIMEZONE = ZoneInfo(os.getenv("BUSINESS_TIMEZONE", "Asia/Kolkata"))
# OPEN_HOUR = int(os.getenv("BUSINESS_OPEN_HOUR", "9"))
# CLOSE_HOUR = int(os.getenv("BUSINESS_CLOSE_HOUR", "10"))

# # ALL_SLOTS = [
# #     "9:00 AM", "10:00 AM", "11:00 AM",
# #     "12:00 PM",
# #     "1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM",
# # ]
# ALL_SLOTS = [
#     "9:00 AM", "10:00 AM", 
# ]
# # ── Import DB store directly ───────────────────────────────────────────────────
# from backend.api.appointments import store, init_db
# init_db()


# def is_business_hours() -> bool:
#     now = datetime.now(TIMEZONE)
#     return now.weekday() < 6 and OPEN_HOUR <= now.hour < CLOSE_HOUR


# # def get_llm():
# #     """Return LLM based on environment config."""
# #     provider = os.getenv("LLM_PROVIDER", "openai").lower()

# #     if provider == "gemini":
# #         from livekit.plugins import google
# #         return google.LLM(model="gemini-2.0-flash")

# #     if provider == "ollama":
# #         from livekit.plugins import openai as lk_openai
# #         return lk_openai.LLM(
# #             model=os.getenv("OLLAMA_MODEL", "llama3.2"),
# #             base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
# #             api_key="ollama",
# #         )

# #     # Default: OpenAI
# #     from livekit.plugins import openai as lk_openai
# #     return lk_openai.LLM(model="gpt-4o-mini")
# def get_llm():
#     provider = os.getenv("LLM_PROVIDER", "groq").lower()

#     if provider == "groq":
#         from livekit.plugins import groq
#         return groq.LLM(model="llama-3.3-70b-versatile")

#     if provider == "gemini":
#         from livekit.plugins import google
#         return google.LLM(model="gemini-2.0-flash")

#     if provider == "ollama":
#         from livekit.plugins import openai as lk_openai
#         return lk_openai.LLM(
#             model=os.getenv("OLLAMA_MODEL", "llama3.2"),
#             base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
#             api_key="ollama",
#         )

#     from livekit.plugins import openai as lk_openai
#     return lk_openai.LLM(model="gpt-4o-mini")

# def get_tts():
#     """Return TTS based on available keys."""
#     if os.getenv("CARTESIA_API_KEY"):
#         from livekit.plugins import cartesia
#         return cartesia.TTS(voice="79a125e8-cd45-4c13-8a67-188112f4dd22")
#     from livekit.plugins import openai as lk_openai
#     return lk_openai.TTS(voice="alloy")


# SYSTEM_PROMPT = """You are MechBot, the after-hours virtual assistant for MechServe Auto Care.

# Your ONLY job: collect customer details and book a service appointment.

# ## Collect in this order:
# 1. Full name
# 2. Phone number
# 3. Email address
# 4. Vehicle make (e.g. Toyota, Honda)
# 5. Vehicle model (e.g. Camry, Civic)
# 6. Vehicle year
# 7. Problem description
# 8. Preferred date (suggest next business day if unsure)
# 9. Preferred time slot

# ## Available time slots:
# ## Morning: 9:00 AM, 10:00 AM, 11:00 AM
# ## Midday: 12:00 PM
# ## Afternoon: 1:00 PM, 2:00 PM, 3:00 PM, 4:00 PM
#   Morning: 9:00 AM, 10:00 AM,

# ## Rules:
# - Always check slot availability before confirming
# - Summarize all details and get confirmation before saving
# - Keep responses short — this is a voice call
# - Be warm and professional
# - Never use bullet points or markdown in speech
# - For pricing questions: say a quote will be given after assessment
# """


# class MechServeAgent(Agent):
#     def __init__(self):
#         super().__init__(instructions=SYSTEM_PROMPT)

#     @function_tool
#     async def check_available_slots(self, date: str) -> str:
#         """
#         Check which appointment slots are available for a given date.
#         Args:
#             date: Date in YYYY-MM-DD format
#         """
#         try:
#             available = store.get_available_slots(date)
#             booked = store.get_booked_slots(date)
#             if not available:
#                 return f"No slots available on {date}. All slots are booked. Please suggest the next day."
#             return (
#                 f"Available slots on {date}: {', '.join(available)}. "
#                 f"Booked: {', '.join(booked) if booked else 'none'}."
#             )
#         except Exception as e:
#             logger.error(f"check_available_slots error: {e}")
#             return "Unable to check slots right now. Please proceed with the customer's preferred time."

#     @function_tool
#     async def get_next_business_days(self) -> str:
#         """Get the next 3 available business days for scheduling."""
#         today = datetime.now(TIMEZONE)
#         days = []
#         check = today + timedelta(days=1)
#         while len(days) < 3:
#             if check.weekday() < 6:  # Mon-Sat
#                 days.append(check.strftime("%Y-%m-%d (%A, %B %d)"))
#             check += timedelta(days=1)
#         return "Next available business days: " + ", ".join(days)

#     @function_tool
#     async def save_appointment(
#         self,
#         customer_name: str,
#         phone: str,
#         email: str,
#         vehicle_make: str,
#         vehicle_model: str,
#         vehicle_year: str,
#         problem_description: str,
#         appointment_date: str,
#         appointment_time: str,
#     ) -> str:
#         """
#         Save the confirmed appointment. Call ONLY after customer confirms all details.
#         Args:
#             customer_name: Customer's full name
#             phone: Phone number
#             email: Email address
#             vehicle_make: Car brand (e.g. Toyota)
#             vehicle_model: Car model (e.g. Camry)
#             vehicle_year: Year of manufacture
#             problem_description: Issue the customer is facing
#             appointment_date: Date in YYYY-MM-DD format
#             appointment_time: Time slot (e.g. 10:00 AM)
#         """
#         try:
#             appt = store.create_appointment(
#                 customer_name=customer_name,
#                 phone=phone,
#                 email=email,
#                 vehicle_make=vehicle_make,
#                 vehicle_model=vehicle_model,
#                 vehicle_year=vehicle_year,
#                 problem_description=problem_description,
#                 appointment_date=appointment_date,
#                 appointment_time=appointment_time,
#             )
#             logger.info(f"Appointment saved: {appt['id']}")
#             return (
#                 f"Appointment confirmed! Booking ID: {appt['id']}. "
#                 f"{customer_name} booked for {appointment_date} at {appointment_time}."
#             )
#         except Exception as e:
#             logger.error(f"save_appointment error: {e}")
#             return (
#                 "Your details have been noted. "
#                 "Our team will call you to confirm the appointment."
#             )


# async def entrypoint(ctx: agents.JobContext):
#     logger.info(f"Agent session starting — room: {ctx.room.name}")
#     await ctx.connect()

#     session = AgentSession(
#         vad=silero.VAD.load(),
#         stt=deepgram.STT(model="nova-2", language="en-IN"),
#         llm=get_llm(),
#         tts=get_tts(),
#     )

#     await session.start(
#         room=ctx.room,
#         agent=MechServeAgent(),
#         room_input_options=RoomInputOptions(),
#     )

#     now = datetime.now(TIMEZONE)
#     hour = now.hour
#     time_greet = "Good morning" if hour < 12 else "Good afternoon" if hour < 10 else "Good evening"

#     if is_business_hours():
#         greeting = (
#             f"{time_greet}! Thank you for calling MechServe Auto Care. "
#             "Our team is available right now. I'm MechBot, your virtual assistant. "
#             "How can I help you today?"
#         )
#     else:
#         greeting = (
#             f"{time_greet}! Thank you for calling MechServe Auto Care. "
#             "Our service station is currently closed — we're open Monday to Saturday, 9 AM to 5 PM. "
#             "I'm MechBot, your after-hours assistant. "
#             "I can help you book an appointment for tomorrow. "
#             "May I have your full name please?"
#         )

#     await session.generate_reply(instructions=greeting)
#     logger.info("Agent greeting sent. Session active.")


# if __name__ == "__main__":
#     agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
# """
# MechServe Voice Agent — Groq STT + LLM, Cartesia TTS
# Run: python run_agent.py dev
# """
# import os
# import logging
# from datetime import datetime, timedelta
# from zoneinfo import ZoneInfo

# from dotenv import load_dotenv
# load_dotenv()

# from livekit import agents
# from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool
# from livekit.plugins import silero

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
# )
# logger = logging.getLogger("mechserve.agent")

# TIMEZONE = ZoneInfo(os.getenv("BUSINESS_TIMEZONE", "Asia/Kolkata"))
# OPEN_HOUR  = int(os.getenv("BUSINESS_OPEN_HOUR",  "9"))
# CLOSE_HOUR = int(os.getenv("BUSINESS_CLOSE_HOUR", "17"))

# ALL_SLOTS = [
#     "9:00 AM", "10:00 AM", "11:00 AM",
#     "12:00 PM",
#     "1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM",
# ]

# # ── DB ────────────────────────────────────────────────────────────────────────
# from backend.api.appointments import store, init_db
# init_db()


# # ── Helpers ───────────────────────────────────────────────────────────────────
# def is_business_hours() -> bool:
#     now = datetime.now(TIMEZONE)
#     return now.weekday() < 6 and OPEN_HOUR <= now.hour < CLOSE_HOUR


# def get_stt():
#     """Groq Whisper STT — fast & free tier."""
#     from livekit.plugins.groq import STT
#     return STT(model="whisper-large-v3-turbo")


# def get_llm():
#     """Groq LLM — llama-3.3-70b-versatile."""
#     from livekit.plugins.groq import LLM
#     return LLM(model="llama-3.3-70b-versatile")


# def get_tts():
#     """Cartesia TTS — free tier."""
#     cartesia_key = os.getenv("CARTESIA_API_KEY")
#     if cartesia_key:
#         from livekit.plugins import cartesia
#         return cartesia.TTS(voice="79a125e8-cd45-4c13-8a67-188112f4dd22")
#     # Fallback: OpenAI TTS (if key available)
#     from livekit.plugins import openai as lk_openai
#     return lk_openai.TTS(voice="alloy")


# # ── System prompt ─────────────────────────────────────────────────────────────
# SYSTEM_PROMPT = """You are MechBot, the virtual assistant for MechServe Auto Care.

# Your ONLY job is to collect customer details and book a service appointment.

# Collect information in this exact order:
# 1. Full name
# 2. Phone number
# 3. Email address
# 4. Vehicle make (example: Toyota, Honda, Maruti)
# 5. Vehicle model (example: Innova, City, Swift)
# 6. Vehicle year
# 7. Problem description
# 8. Preferred appointment date
# 9. Preferred time slot

# Available time slots:
# Morning: 9:00 AM, 10:00 AM, 11:00 AM
# Midday: 12:00 PM
# Afternoon: 1:00 PM, 2:00 PM, 3:00 PM, 4:00 PM

# Important rules:
# - Ask one question at a time
# - Always check slot availability before confirming a time
# - Summarize all details and get customer confirmation before saving
# - Keep all responses short and clear — this is a voice call
# - Be warm, polite, and professional
# - Never use bullet points, numbers, or markdown in your spoken responses
# - For any pricing questions, say a quote will be provided after vehicle assessment
# - If customer is unsure about date, suggest the next available business day
# """


# # ── Agent ─────────────────────────────────────────────────────────────────────
# class MechServeAgent(Agent):
#     def __init__(self):
#         super().__init__(instructions=SYSTEM_PROMPT)

#     @function_tool
#     async def check_available_slots(self, date: str) -> str:
#         """
#         Check which appointment time slots are available for a given date.
#         Args:
#             date: Date in YYYY-MM-DD format (example: 2026-05-13)
#         """
#         try:
#             available = store.get_available_slots(date)
#             booked    = store.get_booked_slots(date)
#             if not available:
#                 return (
#                     f"No slots available on {date}. All slots are fully booked. "
#                     "Please suggest the next available business day."
#                 )
#             return (
#                 f"Available slots on {date}: {', '.join(available)}. "
#                 f"Already booked: {', '.join(booked) if booked else 'none'}."
#             )
#         except Exception as e:
#             logger.error(f"check_available_slots error: {e}")
#             return "Unable to check slots right now. Please proceed with the customer's preferred time."

#     @function_tool
#     async def get_next_business_days(self) -> str:
#         """Get the next 3 available business days for scheduling an appointment."""
#         today = datetime.now(TIMEZONE)
#         days  = []
#         check = today + timedelta(days=1)
#         while len(days) < 3:
#             if check.weekday() < 6:  # Monday=0 … Saturday=5
#                 days.append(check.strftime("%Y-%m-%d (%A, %B %d)"))
#             check += timedelta(days=1)
#         return "Next available business days: " + ", ".join(days)

#     @function_tool
#     async def save_appointment(
#         self,
#         customer_name: str,
#         phone: str,
#         email: str,
#         vehicle_make: str,
#         vehicle_model: str,
#         vehicle_year: str,
#         problem_description: str,
#         appointment_date: str,
#         appointment_time: str,
#     ) -> str:
#         """
#         Save the confirmed appointment to the database.
#         Call this ONLY after the customer has confirmed all their details.

#         Args:
#             customer_name:        Customer full name
#             phone:                Customer phone number
#             email:                Customer email address
#             vehicle_make:         Car brand (example: Toyota)
#             vehicle_model:        Car model (example: Innova)
#             vehicle_year:         Year of manufacture (example: 2021)
#             problem_description:  Issue the customer is facing
#             appointment_date:     Date in YYYY-MM-DD format
#             appointment_time:     Time slot (example: 10:00 AM)
#         """
#         try:
#             appt = store.create_appointment(
#                 customer_name=customer_name,
#                 phone=phone,
#                 email=email,
#                 vehicle_make=vehicle_make,
#                 vehicle_model=vehicle_model,
#                 vehicle_year=vehicle_year,
#                 problem_description=problem_description,
#                 appointment_date=appointment_date,
#                 appointment_time=appointment_time,
#             )
#             logger.info(f"✅ Appointment saved: ID={appt['id']} | {customer_name} | {appointment_date} {appointment_time}")
#             return (
#                 f"Appointment confirmed successfully! "
#                 f"Booking ID is {appt['id']}. "
#                 f"{customer_name} is booked for {appointment_date} at {appointment_time}. "
#                 f"Our team will be ready for you."
#             )
#         except Exception as e:
#             logger.error(f"save_appointment error: {e}")
#             return (
#                 "I have noted all your details. "
#                 "Our team will call you back shortly to confirm the appointment."
#             )


# # ── Entrypoint ────────────────────────────────────────────────────────────────
# async def entrypoint(ctx: agents.JobContext):
#     logger.info(f"Agent session starting — room: {ctx.room.name}")
#     await ctx.connect()

#     session = AgentSession(
#         vad=silero.VAD.load(),
#         stt=get_stt(),   # Groq Whisper
#         llm=get_llm(),   # Groq Llama
#         tts=get_tts(),   # Cartesia
#     )

#     await session.start(
#         room=ctx.room,
#         agent=MechServeAgent(),
#         room_input_options=RoomInputOptions(),
#     )

#     # Greeting based on time of day
#     now   = datetime.now(TIMEZONE)
#     hour  = now.hour
#     if hour < 12:
#         time_greet = "Good morning"
#     elif hour < 17:
#         time_greet = "Good afternoon"
#     else:
#         time_greet = "Good evening"

#     if is_business_hours():
#         greeting = (
#             f"{time_greet}! Thank you for calling MechServe Auto Care. "
#             "Our service team is available right now. "
#             "I am MechBot, your virtual assistant. "
#             "How can I help you today?"
#         )
#     else:
#         greeting = (
#             f"{time_greet}! Thank you for calling MechServe Auto Care. "
#             "Our service station is currently closed. "
#             "We are open Monday to Saturday, 9 AM to 5 PM. "
#             "I am MechBot, your after-hours assistant. "
#             "I can help you book a service appointment right now. "
#             "May I have your full name please?"
#         )

#     await session.generate_reply(instructions=greeting)
#     logger.info("Agent greeting sent. Session active.")


# if __name__ == "__main__":
#     agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
#working
"""
MechServe Voice Agent — Groq STT + LLM, Cartesia TTS
Run: python run_agent.py dev

Status logic:
  - The agent collects customer fields one at a time via store_partial_detail().
  - When ALL fields are collected and customer confirms, save_appointment() is called
    → saved directly as status="completed".
  - If the call cuts at any point before save_appointment() is called, the
    entrypoint's finally block calls agent.save_partial_on_disconnect() which
    saves whatever fields were collected so far as status="pending".
  - If nothing was collected, nothing is saved.
"""
import os
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
load_dotenv()

from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool

# ── Plugin imports MUST be at top level (main thread) ─────────────────────────
from livekit.plugins import silero

from livekit.plugins import cartesia
from livekit.plugins.groq import LLM as GroqLLM, STT as GroqSTT

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("mechserve.agent")

TIMEZONE   = ZoneInfo(os.getenv("BUSINESS_TIMEZONE", "Asia/Kolkata"))
OPEN_HOUR  = int(os.getenv("BUSINESS_OPEN_HOUR",  "9"))
CLOSE_HOUR = int(os.getenv("BUSINESS_CLOSE_HOUR", "10"))

ALL_SLOTS = [
    "9:00 AM", "10:00 AM", "11:00 AM",
    "12:00 PM",
    "1:00 PM",
]

# ── DB ─────────────────────────────────────────────────────────────────────────
from backend.api.appointments import store, init_db
init_db()


# ── Helpers ────────────────────────────────────────────────────────────────────
def is_business_hours() -> bool:
    now = datetime.now(TIMEZONE)
    return now.weekday() < 6 and OPEN_HOUR <= now.hour < CLOSE_HOUR


# ── System prompt ──────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are MechBot, the virtual assistant for MechServe Auto Care.

Your ONLY job is to collect customer details and book a service appointment.

Collect information in this exact order:
1. Full name
2. Phone number
3. Email address
4. Vehicle make (example: Toyota, Honda, Maruti)
5. Vehicle model (example: Innova, City, Swift)
6. Vehicle year
7. Problem description
8. Preferred appointment date
9. Preferred time slot

Available time slots:
Morning: 9:00 AM, 10:00 AM, 11:00 AM
Midday: 12:00 PM
Afternoon: 1:00 PM

Important rules:
- Ask one question at a time
- IMMEDIATELY call store_partial_detail() each time a customer provides a value for any field
- Always check slot availability before confirming a time
- After collecting ALL 9 fields and getting customer confirmation, call save_appointment()
- Keep all responses short and clear — this is a voice call
- Be warm, polite, and professional
- Never use bullet points, numbers, or markdown in your spoken responses
- For any pricing questions, say a quote will be provided after vehicle assessment
- If customer is unsure about date, suggest the next available business day
"""


# ── Agent ──────────────────────────────────────────────────────────────────────
class MechServeAgent(Agent):
    """
    Fields are collected progressively. Each time the customer provides a value
    the LLM calls store_partial_detail() to persist it in self._partial.

    On disconnect:
      - If save_appointment() was already called → status is already "completed", done.
      - Otherwise → save whatever is in self._partial as status="pending".
      - If self._partial is empty → nothing to save.
    """

    # All required fields in collection order
    ALL_FIELDS = [
        "customer_name",
        "phone",
        "email",
        "vehicle_make",
        "vehicle_model",
        "vehicle_year",
        "problem_description",
        "appointment_date",
        "appointment_time",
    ]

    def __init__(self):
        super().__init__(instructions=SYSTEM_PROMPT)
        self._partial: dict = {}          # fields collected so far
        self._appointment_saved = False   # True once save_appointment() succeeds

    # ── Tool 1: store a single field as it is collected ───────────────────────
    @function_tool
    async def store_partial_detail(self, field: str, value: str) -> str:
        """
        Call this immediately whenever the customer provides a value for any field.
        This ensures data is preserved even if the call drops before all fields are collected.

        Args:
            field: One of: customer_name, phone, email, vehicle_make, vehicle_model,
                   vehicle_year, problem_description, appointment_date, appointment_time
            value: The value the customer provided for that field
        """
        valid_fields = set(self.ALL_FIELDS)
        if field not in valid_fields:
            return f"Unknown field '{field}'. Valid fields: {', '.join(self.ALL_FIELDS)}"
        self._partial[field] = value
        logger.info(f"Partial detail stored: {field} = {value!r}  (total: {len(self._partial)}/9)")
        return f"Stored {field}. Collected so far: {len(self._partial)}/9 fields."

    # ── Tool 2: check slots ───────────────────────────────────────────────────
    @function_tool
    async def check_available_slots(self, date: str) -> str:
        """
        Check which appointment time slots are available for a given date.
        Args:
            date: Date in YYYY-MM-DD format (example: 2026-05-13)
        """
        try:
            available = store.get_available_slots(date)
            booked    = store.get_booked_slots(date)
            if not available:
                return (
                    f"No slots available on {date}. All slots are fully booked. "
                    "Please suggest the next available business day."
                )
            return (
                f"Available slots on {date}: {', '.join(available)}. "
                f"Already booked: {', '.join(booked) if booked else 'none'}."
            )
        except Exception as e:
            logger.error(f"check_available_slots error: {e}")
            return "Unable to check slots right now. Please proceed with the customer's preferred time."

    # ── Tool 3: get next business days ────────────────────────────────────────
    @function_tool
    async def get_next_business_days(self) -> str:
        """Get the next 3 available business days for scheduling an appointment."""
        today = datetime.now(TIMEZONE)
        days  = []
        check = today + timedelta(days=1)
        while len(days) < 3:
            if check.weekday() < 6:
                days.append(check.strftime("%Y-%m-%d (%A, %B %d)"))
            check += timedelta(days=1)
        return "Next available business days: " + ", ".join(days)

    # ── Tool 4: final save — called only when ALL fields confirmed ────────────
    @function_tool
    async def save_appointment(
        self,
        customer_name: str,
        phone: str,
        email: str,
        vehicle_make: str,
        vehicle_model: str,
        vehicle_year: str,
        problem_description: str,
        appointment_date: str,
        appointment_time: str,
    ) -> str:
        """
        Save the confirmed appointment to the database.
        Call this ONLY after the customer has confirmed ALL their details.
        The appointment will be saved as status="completed".

        Args:
            customer_name:        Customer full name
            phone:                Customer phone number
            email:                Customer email address
            vehicle_make:         Car brand (example: Toyota)
            vehicle_model:        Car model (example: Innova)
            vehicle_year:         Year of manufacture (example: 2021)
            problem_description:  Issue the customer is facing
            appointment_date:     Date in YYYY-MM-DD format
            appointment_time:     Time slot (example: 10:00 AM)
        """
        try:
            # All fields confirmed → save directly as "completed"
            appt = store.create_appointment(
                status="completed",
                customer_name=customer_name,
                phone=phone,
                email=email,
                vehicle_make=vehicle_make,
                vehicle_model=vehicle_model,
                vehicle_year=vehicle_year,
                problem_description=problem_description,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
            )
            self._appointment_saved = True
            # Keep partial in sync so disconnect handler knows not to save again
            self._partial = {
                "customer_name": customer_name,
                "phone": phone,
                "email": email,
                "vehicle_make": vehicle_make,
                "vehicle_model": vehicle_model,
                "vehicle_year": vehicle_year,
                "problem_description": problem_description,
                "appointment_date": appointment_date,
                "appointment_time": appointment_time,
            }
            logger.info(
                f"Appointment saved [completed]: ID={appt['id']} | "
                f"{customer_name} | {appointment_date} {appointment_time}"
            )
            return (
                f"Appointment confirmed successfully! "
                f"Booking ID is {appt['id']}. "
                f"{customer_name} is booked for {appointment_date} at {appointment_time}. "
                f"Our team will be ready for you."
            )
        except Exception as e:
            logger.error(f"save_appointment error: {e}")
            return (
                "I have noted all your details. "
                "Our team will call you back shortly to confirm the appointment."
            )

    # ── Called by entrypoint on disconnect ────────────────────────────────────
    def save_partial_on_disconnect(self):
        """
        Called in the entrypoint finally block when the room disconnects.

        - If save_appointment() already succeeded → nothing to do (already "completed").
        - If at least one field was collected → save as "pending" so staff can follow up.
        - If nothing was collected → nothing to save.
        """
        if self._appointment_saved:
            logger.info("Call ended — appointment already saved as completed.")
            return

        if not self._partial:
            logger.info("Call ended — no customer details were collected, nothing to save.")
            return

        # Build a record with whatever we have, filling missing fields with placeholders
        placeholder = "—"
        data = {f: self._partial.get(f, placeholder) for f in self.ALL_FIELDS}

        collected = [f for f in self.ALL_FIELDS if f in self._partial]
        missing   = [f for f in self.ALL_FIELDS if f not in self._partial]
        logger.info(
            f"Call cut early — saving partial record as pending. "
            f"Collected: {collected}. Missing: {missing}."
        )

        try:
            # appointment_date and appointment_time must not be empty for the slot check
            # so we bypass the slot check and insert directly via store
            appt_id    = __import__("uuid").uuid4().hex[:8].upper()
            created_at = datetime.now().isoformat()

            import sqlite3
            from backend.api.appointments import DB_PATH
            conn = sqlite3.connect(str(DB_PATH))
            conn.execute("""
                INSERT INTO appointments
                    (id, customer_name, phone, email,
                     vehicle_make, vehicle_model, vehicle_year,
                     problem_description, appointment_date, appointment_time,
                     status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                appt_id,
                data["customer_name"],
                data["phone"],
                data["email"],
                data["vehicle_make"],
                data["vehicle_model"],
                data["vehicle_year"],
                data["problem_description"],
                data["appointment_date"],
                data["appointment_time"],
                "pending",
                created_at,
            ))
            conn.commit()
            conn.close()
            logger.info(f"Partial appointment saved [pending]: ID={appt_id}")
        except Exception as e:
            logger.error(f"save_partial_on_disconnect error: {e}")


# ── Entrypoint ─────────────────────────────────────────────────────────────────
async def entrypoint(ctx: agents.JobContext):
    logger.info(f"Agent session starting — room: {ctx.room.name}")
    await ctx.connect()

    agent = MechServeAgent()

    session = AgentSession(
        vad=silero.VAD.load(),
        stt=GroqSTT(model="whisper-large-v3-turbo"),
        # llm=GroqLLM(model="llama-3.3-70b-versatile"),
        llm=GroqLLM(model="llama-3.1-8b-instant"),
        tts=cartesia.TTS(voice="79a125e8-cd45-4c13-8a67-188112f4dd22"),
    )

    await session.start(
        room=ctx.room,
        agent=agent,
        room_input_options=RoomInputOptions(),
    )

    # Greeting based on time of day
    now  = datetime.now(TIMEZONE)
    hour = now.hour
    if hour < 12:
        time_greet = "Good morning"
    elif hour < 17:
        time_greet = "Good afternoon"
    else:
        time_greet = "Good evening"

    if is_business_hours():
        greeting = (
            f"{time_greet}! Thank you for calling MechServe Auto Care. "
            "Our service team is available right now. "
            "I am MechBot, your virtual assistant. "
            "How can I help you today?"
        )
    else:
        greeting = (
            f"{time_greet}! Thank you for calling MechServe Auto Care. "
            "Our service station is currently closed. "
            "We are open Monday to Saturday, 9 AM to 5 PM. "
            "I am MechBot, your after-hours assistant. "
            "I can help you book a service appointment right now. "
            "May I have your full name please?"
        )

    await session.generate_reply(instructions=greeting)
    logger.info("Agent greeting sent. Session active.")

    # ── Wait for session to end, then finalise status ─────────────────────────
    try:
        await session.wait()
    except Exception:
        pass
    finally:
        # This runs whether the call ended cleanly or was cut early.
        # The agent's own flag (_appointment_saved) decides what happens inside.
        agent.save_partial_on_disconnect()
        logger.info("Session ended — status finalised.")


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))

"""
MechServe Voice Agent
Run: python run_agent.py dev
"""
import os
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
load_dotenv()

from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool
from livekit.plugins import silero, deepgram

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("mechserve.agent")

TIMEZONE = ZoneInfo(os.getenv("BUSINESS_TIMEZONE", "Asia/Kolkata"))
OPEN_HOUR = int(os.getenv("BUSINESS_OPEN_HOUR", "9"))
CLOSE_HOUR = int(os.getenv("BUSINESS_CLOSE_HOUR", "10"))

# ALL_SLOTS = [
#     "9:00 AM", "10:00 AM", "11:00 AM",
#     "12:00 PM",
#     "1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM",
# ]
ALL_SLOTS = [
    "9:00 AM", "10:00 AM", 
]
# ── Import DB store directly ───────────────────────────────────────────────────
from backend.api.appointments import store, init_db
init_db()


def is_business_hours() -> bool:
    now = datetime.now(TIMEZONE)
    return now.weekday() < 6 and OPEN_HOUR <= now.hour < CLOSE_HOUR


# def get_llm():
#     """Return LLM based on environment config."""
#     provider = os.getenv("LLM_PROVIDER", "openai").lower()

#     if provider == "gemini":
#         from livekit.plugins import google
#         return google.LLM(model="gemini-2.0-flash")

#     if provider == "ollama":
#         from livekit.plugins import openai as lk_openai
#         return lk_openai.LLM(
#             model=os.getenv("OLLAMA_MODEL", "llama3.2"),
#             base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
#             api_key="ollama",
#         )

#     # Default: OpenAI
#     from livekit.plugins import openai as lk_openai
#     return lk_openai.LLM(model="gpt-4o-mini")
def get_llm():
    provider = os.getenv("LLM_PROVIDER", "groq").lower()

    if provider == "groq":
        from livekit.plugins import groq
        return groq.LLM(model="llama-3.3-70b-versatile")

    if provider == "gemini":
        from livekit.plugins import google
        return google.LLM(model="gemini-2.0-flash")

    if provider == "ollama":
        from livekit.plugins import openai as lk_openai
        return lk_openai.LLM(
            model=os.getenv("OLLAMA_MODEL", "llama3.2"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
            api_key="ollama",
        )

    from livekit.plugins import openai as lk_openai
    return lk_openai.LLM(model="gpt-4o-mini")

def get_tts():
    """Return TTS based on available keys."""
    if os.getenv("CARTESIA_API_KEY"):
        from livekit.plugins import cartesia
        return cartesia.TTS(voice="79a125e8-cd45-4c13-8a67-188112f4dd22")
    from livekit.plugins import openai as lk_openai
    return lk_openai.TTS(voice="alloy")


SYSTEM_PROMPT = """You are MechBot, the after-hours virtual assistant for MechServe Auto Care.

Your ONLY job: collect customer details and book a service appointment.

## Collect in this order:
1. Full name
2. Phone number
3. Email address
4. Vehicle make (e.g. Toyota, Honda)
5. Vehicle model (e.g. Camry, Civic)
6. Vehicle year
7. Problem description
8. Preferred date (suggest next business day if unsure)
9. Preferred time slot

## Available time slots:
## Morning: 9:00 AM, 10:00 AM, 11:00 AM
## Midday: 12:00 PM
## Afternoon: 1:00 PM, 2:00 PM, 3:00 PM, 4:00 PM
  Morning: 9:00 AM, 10:00 AM,

## Rules:
- Always check slot availability before confirming
- Summarize all details and get confirmation before saving
- Keep responses short — this is a voice call
- Be warm and professional
- Never use bullet points or markdown in speech
- For pricing questions: say a quote will be given after assessment
"""


class MechServeAgent(Agent):
    def __init__(self):
        super().__init__(instructions=SYSTEM_PROMPT)

    @function_tool
    async def check_available_slots(self, date: str) -> str:
        """
        Check which appointment slots are available for a given date.
        Args:
            date: Date in YYYY-MM-DD format
        """
        try:
            available = store.get_available_slots(date)
            booked = store.get_booked_slots(date)
            if not available:
                return f"No slots available on {date}. All slots are booked. Please suggest the next day."
            return (
                f"Available slots on {date}: {', '.join(available)}. "
                f"Booked: {', '.join(booked) if booked else 'none'}."
            )
        except Exception as e:
            logger.error(f"check_available_slots error: {e}")
            return "Unable to check slots right now. Please proceed with the customer's preferred time."

    @function_tool
    async def get_next_business_days(self) -> str:
        """Get the next 3 available business days for scheduling."""
        today = datetime.now(TIMEZONE)
        days = []
        check = today + timedelta(days=1)
        while len(days) < 3:
            if check.weekday() < 6:  # Mon-Sat
                days.append(check.strftime("%Y-%m-%d (%A, %B %d)"))
            check += timedelta(days=1)
        return "Next available business days: " + ", ".join(days)

    @function_tool
    async def save_appointment(
        self,
        customer_name: str,
        phone: str,
        email: str,
        vehicle_make: str,
        vehicle_model: str,
        vehicle_year: str,
        problem_description: str,
        appointment_date: str,
        appointment_time: str,
    ) -> str:
        """
        Save the confirmed appointment. Call ONLY after customer confirms all details.
        Args:
            customer_name: Customer's full name
            phone: Phone number
            email: Email address
            vehicle_make: Car brand (e.g. Toyota)
            vehicle_model: Car model (e.g. Camry)
            vehicle_year: Year of manufacture
            problem_description: Issue the customer is facing
            appointment_date: Date in YYYY-MM-DD format
            appointment_time: Time slot (e.g. 10:00 AM)
        """
        try:
            appt = store.create_appointment(
                customer_name=customer_name,
                phone=phone,
                email=email,
                vehicle_make=vehicle_make,
                vehicle_model=vehicle_model,
                vehicle_year=vehicle_year,
                problem_description=problem_description,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
            )
            logger.info(f"Appointment saved: {appt['id']}")
            return (
                f"Appointment confirmed! Booking ID: {appt['id']}. "
                f"{customer_name} booked for {appointment_date} at {appointment_time}."
            )
        except Exception as e:
            logger.error(f"save_appointment error: {e}")
            return (
                "Your details have been noted. "
                "Our team will call you to confirm the appointment."
            )


async def entrypoint(ctx: agents.JobContext):
    logger.info(f"Agent session starting — room: {ctx.room.name}")
    await ctx.connect()

    session = AgentSession(
        vad=silero.VAD.load(),
        stt=deepgram.STT(model="nova-2", language="en-IN"),
        llm=get_llm(),
        tts=get_tts(),
    )

    await session.start(
        room=ctx.room,
        agent=MechServeAgent(),
        room_input_options=RoomInputOptions(),
    )

    now = datetime.now(TIMEZONE)
    hour = now.hour
    time_greet = "Good morning" if hour < 12 else "Good afternoon" if hour < 10 else "Good evening"

    if is_business_hours():
        greeting = (
            f"{time_greet}! Thank you for calling MechServe Auto Care. "
            "Our team is available right now. I'm MechBot, your virtual assistant. "
            "How can I help you today?"
        )
    else:
        greeting = (
            f"{time_greet}! Thank you for calling MechServe Auto Care. "
            "Our service station is currently closed — we're open Monday to Saturday, 9 AM to 5 PM. "
            "I'm MechBot, your after-hours assistant. "
            "I can help you book an appointment for tomorrow. "
            "May I have your full name please?"
        )

    await session.generate_reply(instructions=greeting)
    logger.info("Agent greeting sent. Session active.")


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
"""
MechServe Voice Agent — Groq STT + LLM, Cartesia TTS
Run: python run_agent.py dev
"""
import os
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
load_dotenv()

from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool
from livekit.plugins import silero

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("mechserve.agent")

TIMEZONE = ZoneInfo(os.getenv("BUSINESS_TIMEZONE", "Asia/Kolkata"))
OPEN_HOUR  = int(os.getenv("BUSINESS_OPEN_HOUR",  "9"))
CLOSE_HOUR = int(os.getenv("BUSINESS_CLOSE_HOUR", "17"))

ALL_SLOTS = [
    "9:00 AM", "10:00 AM", "11:00 AM",
    "12:00 PM",
    "1:00 PM", "2:00 PM", "3:00 PM", "4:00 PM",
]

# ── DB ────────────────────────────────────────────────────────────────────────
from backend.api.appointments import store, init_db
init_db()


# ── Helpers ───────────────────────────────────────────────────────────────────
def is_business_hours() -> bool:
    now = datetime.now(TIMEZONE)
    return now.weekday() < 6 and OPEN_HOUR <= now.hour < CLOSE_HOUR


def get_stt():
    """Groq Whisper STT — fast & free tier."""
    from livekit.plugins.groq import STT
    return STT(model="whisper-large-v3-turbo")


def get_llm():
    """Groq LLM — llama-3.3-70b-versatile."""
    from livekit.plugins.groq import LLM
    return LLM(model="llama-3.3-70b-versatile")


def get_tts():
    """Cartesia TTS — free tier."""
    cartesia_key = os.getenv("CARTESIA_API_KEY")
    if cartesia_key:
        from livekit.plugins import cartesia
        return cartesia.TTS(voice="79a125e8-cd45-4c13-8a67-188112f4dd22")
    # Fallback: OpenAI TTS (if key available)
    from livekit.plugins import openai as lk_openai
    return lk_openai.TTS(voice="alloy")


# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are MechBot, the virtual assistant for MechServe Auto Care.

Your ONLY job is to collect customer details and book a service appointment.

Collect information in this exact order:
1. Full name
2. Phone number
3. Email address
4. Vehicle make (example: Toyota, Honda, Maruti)
5. Vehicle model (example: Innova, City, Swift)
6. Vehicle year
7. Problem description
8. Preferred appointment date
9. Preferred time slot

Available time slots:
Morning: 9:00 AM, 10:00 AM, 11:00 AM
Midday: 12:00 PM
Afternoon: 1:00 PM, 2:00 PM, 3:00 PM, 4:00 PM

Important rules:
- Ask one question at a time
- Always check slot availability before confirming a time
- Summarize all details and get customer confirmation before saving
- Keep all responses short and clear — this is a voice call
- Be warm, polite, and professional
- Never use bullet points, numbers, or markdown in your spoken responses
- For any pricing questions, say a quote will be provided after vehicle assessment
- If customer is unsure about date, suggest the next available business day
- If the customer wants to hang up or the call is ending before all details are collected, immediately call save_pending_appointment with whatever details you have so far. Never let a call end without saving partial information.
- Only call save_appointment (completed) after the customer has confirmed ALL details.
"""


# ── Agent ─────────────────────────────────────────────────────────────────────
class MechServeAgent(Agent):
    """MechServe booking agent that tracks partial details for early call cutoff."""

    def __init__(self):
        super().__init__(instructions=SYSTEM_PROMPT)
        # Track collected fields so the disconnect handler can auto-save them
        self._collected: dict = {}
        self._appointment_saved: bool = False

    @function_tool
    async def check_available_slots(self, date: str) -> str:
        """
        Check which appointment time slots are available for a given date.
        Args:
            date: Date in YYYY-MM-DD format (example: 2026-05-13)
        """
        try:
            available = store.get_available_slots(date)
            booked    = store.get_booked_slots(date)
            if not available:
                return (
                    f"No slots available on {date}. All slots are fully booked. "
                    "Please suggest the next available business day."
                )
            return (
                f"Available slots on {date}: {', '.join(available)}. "
                f"Already booked: {', '.join(booked) if booked else 'none'}."
            )
        except Exception as e:
            logger.error(f"check_available_slots error: {e}")
            return "Unable to check slots right now. Please proceed with the customer's preferred time."

    @function_tool
    async def get_next_business_days(self) -> str:
        """Get the next 3 available business days for scheduling an appointment."""
        today = datetime.now(TIMEZONE)
        days  = []
        check = today + timedelta(days=1)
        while len(days) < 3:
            if check.weekday() < 6:  # Monday=0 … Saturday=5
                days.append(check.strftime("%Y-%m-%d (%A, %B %d)"))
            check += timedelta(days=1)
        return "Next available business days: " + ", ".join(days)

    @function_tool
    async def save_appointment(
        self,
        customer_name: str,
        phone: str,
        email: str,
        vehicle_make: str,
        vehicle_model: str,
        vehicle_year: str,
        problem_description: str,
        appointment_date: str,
        appointment_time: str,
    ) -> str:
        """
        Save the confirmed appointment to the database.
        Call this ONLY after the customer has confirmed all their details.

        Args:
            customer_name:        Customer full name
            phone:                Customer phone number
            email:                Customer email address
            vehicle_make:         Car brand (example: Toyota)
            vehicle_model:        Car model (example: Innova)
            vehicle_year:         Year of manufacture (example: 2021)
            problem_description:  Issue the customer is facing
            appointment_date:     Date in YYYY-MM-DD format
            appointment_time:     Time slot (example: 10:00 AM)
        """
        # Keep a copy so the disconnect handler won't double-save
        self._collected = {
            "customer_name": customer_name,
            "phone": phone,
            "email": email,
            "vehicle_make": vehicle_make,
            "vehicle_model": vehicle_model,
            "vehicle_year": vehicle_year,
            "problem_description": problem_description,
            "appointment_date": appointment_date,
            "appointment_time": appointment_time,
        }
        try:
            appt = store.create_appointment(
                status="completed",
                customer_name=customer_name,
                phone=phone,
                email=email,
                vehicle_make=vehicle_make,
                vehicle_model=vehicle_model,
                vehicle_year=vehicle_year,
                problem_description=problem_description,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
            )
            self._appointment_saved = True
            logger.info(f"✅ Appointment saved [completed]: ID={appt['id']} | {customer_name} | {appointment_date} {appointment_time}")
            return (
                f"Appointment confirmed successfully! "
                f"Booking ID is {appt['id']}. "
                f"{customer_name} is booked for {appointment_date} at {appointment_time}. "
                f"Our team will be ready for you."
            )
        except Exception as e:
            logger.error(f"save_appointment error: {e}")
            return (
                "I have noted all your details. "
                "Our team will call you back shortly to confirm the appointment."
            )

    @function_tool
    async def save_pending_appointment(
        self,
        customer_name: str = "",
        phone: str = "",
        email: str = "",
        vehicle_make: str = "",
        vehicle_model: str = "",
        vehicle_year: str = "",
        problem_description: str = "",
        appointment_date: str = "",
        appointment_time: str = "",
    ) -> str:
        """
        Save partial appointment details when the call is cut short or the customer
        needs to hang up before providing all information.
        Call this immediately if the call is ending early — pass whatever details
        you have collected so far. Missing fields can be left as empty strings.

        Args:
            customer_name:        Customer full name (may be partial or empty)
            phone:                Customer phone number (may be empty)
            email:                Customer email address (may be empty)
            vehicle_make:         Car brand (may be empty)
            vehicle_model:        Car model (may be empty)
            vehicle_year:         Year of manufacture (may be empty)
            problem_description:  Issue the customer is facing (may be empty)
            appointment_date:     Date in YYYY-MM-DD format (may be empty)
            appointment_time:     Time slot (may be empty)
        """
        # Merge with anything already tracked
        self._collected.update({
            k: v for k, v in {
                "customer_name": customer_name,
                "phone": phone,
                "email": email,
                "vehicle_make": vehicle_make,
                "vehicle_model": vehicle_model,
                "vehicle_year": vehicle_year,
                "problem_description": problem_description,
                "appointment_date": appointment_date,
                "appointment_time": appointment_time,
            }.items() if v  # only overwrite if non-empty
        })
        try:
            appt = store.create_appointment(
                status="pending",
                customer_name=self._collected.get("customer_name") or "Unknown",
                phone=self._collected.get("phone") or "N/A",
                email=self._collected.get("email") or "N/A",
                vehicle_make=self._collected.get("vehicle_make") or "N/A",
                vehicle_model=self._collected.get("vehicle_model") or "N/A",
                vehicle_year=self._collected.get("vehicle_year") or "N/A",
                problem_description=self._collected.get("problem_description") or "N/A",
                appointment_date=self._collected.get("appointment_date") or "TBD",
                appointment_time=self._collected.get("appointment_time") or "TBD",
            )
            self._appointment_saved = True
            logger.info(f"💾 Pending appointment saved: ID={appt['id']} — partial data: {self._collected}")
            return (
                f"Your details have been saved with ID {appt['id']}. "
                "Our team will call you back to complete the booking."
            )
        except Exception as e:
            logger.error(f"save_pending_appointment error: {e}")
            return "Unable to save at this moment. Our team will call you back."

    @function_tool
    async def update_collected_field(self, field: str, value: str) -> str:
        """
        Internally track a single collected field so it can be saved on disconnect.
        Call this after each piece of information is confirmed by the customer.

        Args:
            field: One of: customer_name, phone, email, vehicle_make, vehicle_model,
                   vehicle_year, problem_description, appointment_date, appointment_time
            value: The confirmed value for that field
        """
        valid_fields = {
            "customer_name", "phone", "email", "vehicle_make", "vehicle_model",
            "vehicle_year", "problem_description", "appointment_date", "appointment_time"
        }
        if field in valid_fields and value:
            self._collected[field] = value
            logger.debug(f"Field tracked: {field}={value}")
            return f"Noted: {field} = {value}"
        return f"Unknown field '{field}' — not tracked."


# ── Entrypoint ────────────────────────────────────────────────────────────────
async def entrypoint(ctx: agents.JobContext):
    logger.info(f"Agent session starting — room: {ctx.room.name}")
    await ctx.connect()

    mechserve_agent = MechServeAgent()

    session = AgentSession(
        vad=silero.VAD.load(),
        stt=get_stt(),   # Groq Whisper
        llm=get_llm(),   # Groq Llama
        tts=get_tts(),   # Cartesia
    )

    await session.start(
        room=ctx.room,
        agent=mechserve_agent,
        room_input_options=RoomInputOptions(),
    )

    # ── Auto-save partial details on unexpected disconnect ────────────────────
    @ctx.room.on("disconnected")
    def on_room_disconnected(*_args):
        """Fires when the room disconnects for any reason (call drop, network loss, etc.)."""
        if mechserve_agent._appointment_saved:
            logger.info("Room disconnected — appointment already saved, nothing to do.")
            return
        collected = mechserve_agent._collected
        if not collected:
            logger.info("Room disconnected — no details collected, skipping auto-save.")
            return
        try:
            appt = store.create_appointment(
                status="pending",
                customer_name=collected.get("customer_name") or "Unknown",
                phone=collected.get("phone") or "N/A",
                email=collected.get("email") or "N/A",
                vehicle_make=collected.get("vehicle_make") or "N/A",
                vehicle_model=collected.get("vehicle_model") or "N/A",
                vehicle_year=collected.get("vehicle_year") or "N/A",
                problem_description=collected.get("problem_description") or "N/A",
                appointment_date=collected.get("appointment_date") or "TBD",
                appointment_time=collected.get("appointment_time") or "TBD",
            )
            mechserve_agent._appointment_saved = True
            logger.info(f"💾 Auto-saved pending appointment on disconnect: ID={appt['id']} — {collected}")
        except Exception as e:
            logger.error(f"Auto-save on disconnect failed: {e}")

    # Greeting based on time of day
    now   = datetime.now(TIMEZONE)
    hour  = now.hour
    if hour < 12:
        time_greet = "Good morning"
    elif hour < 17:
        time_greet = "Good afternoon"
    else:
        time_greet = "Good evening"

    if is_business_hours():
        greeting = (
            f"{time_greet}! Thank you for calling MechServe Auto Care. "
            "Our service team is available right now. "
            "I am MechBot, your virtual assistant. "
            "How can I help you today?"
        )
    else:
        greeting = (
            f"{time_greet}! Thank you for calling MechServe Auto Care. "
            "Our service station is currently closed. "
            "We are open Monday to Saturday, 9 AM to 5 PM. "
            "I am MechBot, your after-hours assistant. "
            "I can help you book a service appointment right now. "
            "May I have your full name please?"
        )

    await session.generate_reply(instructions=greeting)
    logger.info("Agent greeting sent. Session active.")


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))

