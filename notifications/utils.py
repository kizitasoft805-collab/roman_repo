import os
import requests
from base64 import b64encode
from members.models import ChurchMember  # Import the model

# Beem API configuration
BEEM_API_KEY = os.getenv("BEEM_API_KEY")
BEEM_SECRET_KEY = os.getenv("BEEM_SECRET_KEY")
BEEM_SENDER_ID = os.getenv("BEEM_SENDER_ID", "")  # Default sender for trial
API_URL = "https://apisms.beem.africa/v1/send"

def format_phone_number(phone_number):
    """Removes '+' from phone number to match Beem's required format."""
    return phone_number.replace("+", "")

def send_sms_to_member(member_id):
    """
    Sends an SMS to a church member with their details.
    """
    try:
        # Retrieve church member from the database
        member = ChurchMember.objects.get(member_id=member_id)
        formatted_phone = format_phone_number(member.phone_number)

        # Prepare the message with member details
        message = (
            f"Hello {member.full_name},\n"
            f"Member ID: {member.member_id}\n"
            f"Status: {member.status}\n"
            f"Gender: {member.gender}\n"
            f"Community: {member.community.name if member.community else 'N/A'}\n"
            f"Thank you for being part of our church!"
        )

        # Beem API Authentication
        auth_encoded = b64encode(f"{BEEM_API_KEY}:{BEEM_SECRET_KEY}".encode()).decode()

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Basic {auth_encoded}",
        }

        payload = {
            "source_addr": BEEM_SENDER_ID,  # Default Beem sender
            "schedule_time": "",
            "encoding": 0,
            "message": message,
            "recipients": [{"recipient_id": 1, "dest_addr": formatted_phone}],
        }

        # Send request to Beem API
        response = requests.post(API_URL, json=payload, headers=headers)
        response_data = response.json()

        # Handle API response
        if response.status_code == 200 and response_data.get("successful"):
            return {"status": "success", "message": "SMS sent successfully", "response": response_data}
        else:
            return {"status": "error", "message": "Failed to send SMS", "response": response_data}

    except ChurchMember.DoesNotExist:
        return {"status": "error", "message": "Church Member not found"}
    except requests.exceptions.RequestException as e:
        return {"status": "error", "message": str(e)}
