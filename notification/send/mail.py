import smtplib, os, json
from email.message import EmailMessage
import logging

logger = logging.getLogger(__name__)

def notification(message):
    message = json.loads(message)
    text_file_id = message["text_file_id"]
    mail_message = f"text file_id: {text_file_id} is now ready to download!"
    logger.info(mail_message)
    print(mail_message)
    
    # Uncomment the code below and configure environment variables for production use
    
    # try:
    #     message = json.loads(message)
    #     text_file_id = message["text_file_id"]
    #     sender_address = os.getenv("EMAIL_SENDER_ADDRESS")
    #     sender_password = os.getenv("EMAIL_SENDER_PASSWORD")
    #     receiver_address = message['email']

    #     # Create email message
    #     msg = EmailMessage()
    #     msg.set_content(mail_message)
    #     msg['Subject'] = "Text file ready"
    #     msg['From'] = sender_address
    #     msg['To'] = receiver_address

    #     # Send email via SMTP
    #     session = smtplib.SMTP(os.getenv("SMTP_SERVER"), os.getenv("SMTP_PORT"))
    #     session.starttls()  # Enable encryption
    #     session.login(sender_address, sender_password)
    #     session.send_message(msg, sender_address, receiver_address)
    #     session.quit()
    #     print("Email sent successfully")
    # except Exception as e:
    #     print(f"Failed to send email: {e}")
    #     return e