import os
import re
from PIL import Image, ImageDraw, ImageFont

# Constants
BACKGROUND_IMG_PATH = 'certificate-background.png'
FONT_PATH = "Poppins-Bold.ttf"
OUTPUT_DIR_PATH = "output"
TEXT_COLOR = (0, 0, 0)
FONT_SIZE = 250

def CertificateFileName(name):
    """
    Generate filename for the certificate image based on the person's name.
    """
    filename = f"certificate-{name.replace(' ', '-').lower()}.png"
    return os.path.join(OUTPUT_DIR_PATH, filename)

def DesignCertificate(name):
    """
    Design a certificate image for the given name.
    """
    if not os.path.exists(OUTPUT_DIR_PATH):
        os.makedirs(OUTPUT_DIR_PATH)

    name = re.sub(r"\s+", " ", name.strip())

    background_img = Image.open(BACKGROUND_IMG_PATH)
    draw = ImageDraw.Draw(background_img)
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)

    text_width, text_height = draw.textsize(name, font)
    x_position = (background_img.width - text_width) / 2
    y_position = 2100  # Sesuaikan dengan desain template

    draw.text((x_position, y_position), name, font=font, fill=TEXT_COLOR)

    output_filename = CertificateFileName(name)
    background_img.save(output_filename)
    print(f"Sertifikat disimpan: {output_filename}")
