from fastapi import APIRouter
from pydantic import BaseModel
from twilio.rest import Client
from fastapi import Request
from fastapi.responses import Response
from twilio.twiml.messaging_response import MessagingResponse
import requests
from twilio.twiml.voice_response import VoiceResponse
from fastapi.responses import Response
router = APIRouter()

# Replace with your real values
ACCOUNT_SID = "ACbea2bcdccbde371f70531b47eb115fa3"
AUTH_TOKEN = "846491cf022da4793c311e5dad4b2f1a"
TWILIO_SMS_NUMBER = "13092282674"
WHATSAPP_SANDBOX_NUMBER = "14155238886"
JOIN_CODE = "gave-rough"

client = Client(ACCOUNT_SID, AUTH_TOKEN)



class UserInput(BaseModel):
    name: str
    phoneNumber: str


@router.post("/register")
async def register_user(user: UserInput):

    full_number = "+91" + user.phoneNumber

    wa_link = f"https://wa.me/{WHATSAPP_SANDBOX_NUMBER}?text={JOIN_CODE.replace(' ', '%20')}"

    message = client.messages.create(
        body=f"Hi {user.name}, click below to upload your prescription:\n{wa_link}",
        from_=TWILIO_SMS_NUMBER,
        to=full_number
    )

    return {"status": "SMS sent successfully"}


@router.post("/whatsapp")
async def whatsapp_webhook(request: Request):
    form = await request.form()

    body = form.get("Body", "").lower()
    num_media = int(form.get("NumMedia", 0))

    resp = MessagingResponse()

    # If user sends image
    if num_media > 0:
        media_url = form.get("MediaUrl0")
        content_type = form.get("MediaContentType0")

        response = requests.get(
            media_url,
            auth=(ACCOUNT_SID, AUTH_TOKEN)
        )

        file_extension = content_type.split("/")[-1]
        filename = f"prescription.{file_extension}"

        with open(filename, "wb") as f:
            f.write(response.content)

        resp.message("Prescription received. Processing now.")

    # If greeting
    elif "hi" in body or "hello" in body:
        resp.message("Hi 👋 Please upload your prescription image 📸")

    # Anything else
    else:
        resp.message("Please send a valid prescription image 📸")

    return Response(str(resp), media_type="application/xml")



@router.post("/voice")
async def voice_webhook():
    
    response = VoiceResponse()

    response.say(
        "మీరు ఇప్పుడు మీ మందు తీసుకోవాలి. దయచేసి సమయానికి మందులు తీసుకోండి.",
        voice="alice",
        language="te-IN"
    )

    return Response(str(response), media_type="application/xml")
from twilio.rest import Client

client = Client(ACCOUNT_SID, AUTH_TOKEN)

call = client.calls.create(
    to="+918008456219",
    from_="+13092282674",
    url="https://clarine-unaffected-maynard.ngrok-free.dev/voice"
)

print("Call initiated")


