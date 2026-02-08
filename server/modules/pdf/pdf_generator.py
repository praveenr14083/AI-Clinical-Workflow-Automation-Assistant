from reportlab.pdfgen import canvas


def generate_pdf(text, filename="discharge.pdf"):

    c = canvas.Canvas(filename)

    y = 800
    for line in text.split("\n"):
        c.drawString(40, y, line)
        y -= 20

    c.save()
    return filename
