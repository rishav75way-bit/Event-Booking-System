import qrcode
from io import BytesIO
def generate_qr_code(data: str) -> BytesIO:
    """
    Generates a QR code image from the provided data string.
    Returns the image as a BytesIO object (PNG format).
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img_byte_arr = BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    return img_byte_arr
