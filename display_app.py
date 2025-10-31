from guizero import App, Picture, Box, Text, TextBox, PushButton
from datetime import datetime
from fpdf import FPDF
from dotenv import load_dotenv
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import ssl
import smtplib
import pymupdf
from typing import Callable

# Load environment variables from a .env file if present
load_dotenv()

# Retrieve credentials from environment
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
APP_PASSWORD = os.getenv("APP_PASSWORD")

FONT1 = "Times"
FONT2 = "Times"

app_instance = None

EMAIL_HTML = '''
<html>
  <body>
    <b>Yay! You've received your KeepSketch!</b>
    <p>If you're getting this email, that means you attended an event and bought a KeepSketch.</p>
    <p>This is a fun, modified picture of you with a mysterious fortune.</p>
    <p>If you hadn't had a KeepSketch made for you, someone else may have put in the wrong email.</p>
    <p>But, without further ado, here's your card:</p>
    <img src="cid:imageid" width="700">
  </body>
</html>
'''

def send_email(recipient_address) -> None:
    def attach_file_to_email(email, filename, final_email_filename, extra_headers=None):
        # open attachment file for reading in binary mode
        # make it a MIMEApplication instance
        with open(filename, "rb") as f:
            file_attachment = MIMEApplication(f.read())
        #Add header and name to the attachment
        file_attachment.add_header(
            "Content-Disposition",
            f"attachment; filename={final_email_filename}"
        )
        # Set up the input extra_headers for img
        ## Default is None: since for regular file attachments, it's not needed
        ## When given a value: the following code will run
            ### Used to set the cid for image
        if extra_headers is not None:
            for name, value in extra_headers.items():
                file_attachment.add_header(name, value)
        # attach file to message of email
        email.attach(file_attachment)

    email = MIMEMultipart()

    email["From"] = EMAIL_ADDRESS
    email["To"] = recipient_address
    email["Subject"] = f"Your KeepSketch {format_date_m_d_yy()}"
    
    email.attach(MIMEText(EMAIL_HTML, "html"))
    attach_file_to_email(
        email=email,
        filename="keepsketch.png",
        final_email_filename=f"keepsketch_{format_date_m_d_yy().replace('.', '_')}.png",
        extra_headers={"Content-ID": "<imageid>"}
    )

    context = ssl.create_default_context() # security stuff

    with smtplib.SMTP_SSL(
        "smtp.gmail.com", # server
        465,              # port
        context=context   # context
    ) as smtp:
        smtp.login(EMAIL_ADDRESS, APP_PASSWORD)
        smtp.sendmail(EMAIL_ADDRESS, recipient_address, email.as_string())

    # Close the app after sending
    global app_instance
    if app_instance is not None:
        app_instance.destroy()
    
    reset_app()

def format_date_m_d_yy() -> str:
    dt = datetime.now()
    yy = dt.year % 100
    return f"{dt.month}.{dt.day}.{yy:02d}"

def export_pdf(fortune: str, image_path: str, output_path: str = "keepsketch.pdf"):
    pdf = FPDF(unit="mm", format="Letter")
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Date at top
    date_text = format_date_m_d_yy()
    # Bigger, bold date for emphasis
    pdf.set_font(FONT1, style="B", size=64)
    page_w = pdf.w - 2 * pdf.l_margin
    date_w = pdf.get_string_width(date_text)
    pdf.set_xy((pdf.w - date_w) / 2, 20)
    pdf.cell(w=date_w, h=12, txt=date_text, ln=1)

    pdf.ln(16)

    # Control the width of the image to fit nicely on the PDF (e.g., 120mm wide, centered)
    img_dim = 140
    x_pos = (pdf.w - img_dim) / 2
    pdf.image(image_path, x=x_pos, w=img_dim, h=img_dim)

    pdf.ln(16)

    # Fortune (center aligned, consistent font with date)
    pdf.set_font(FONT2, style="I", size=36)
    # Increase line height (h) for less squished text
    pdf.multi_cell(w=page_w, h=14, txt=fortune or "", align='C')

    pdf.output(output_path)

    # Convert pdf to png for putting into email easier

    doc = pymupdf.open(output_path) # open pdf
    pix = doc[0].get_pixmap() # render (only one page) to an image
    pix.save("keepsketch.png") # save image as png

def launchDisplayApp(fortune: str, launch_camera_app=Callable[[], None]) -> None:
    """Launch a simple display app to show the image and its fortune."""
    image_path = "captured_image.png"

    global reset_app
    reset_app = launch_camera_app

    # Export PDF on open
    export_pdf(fortune=fortune, image_path=image_path, output_path="keepsketch.pdf")

    global app_instance
    app_instance = App(title="Display App", width=800, height=800)

    main_box = Box(app_instance, layout="vertical")

    Picture(main_box, image="keepsketch.png", width=425, height=550, align="top")

    global email_input
    email_row = Box(main_box, layout="grid")
    Text(email_row, text="Email:", grid=[0, 0])
    email_input = TextBox(email_row, width=30, grid=[1, 0])
    PushButton(email_row, text="Send", command=lambda:send_email(email_input.value), grid=[2, 0])

    app_instance.display()

if __name__ == "__main__":
    launchDisplayApp("Placeholder for a fortune.")
