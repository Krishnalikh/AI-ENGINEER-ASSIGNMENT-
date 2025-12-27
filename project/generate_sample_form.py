from PIL import Image, ImageDraw, ImageFont
import os


def create_sample_form(filename="samples/sample_form_1.jpg"):
    width, height = 800, 1000
    background_color = (255, 255, 255)
    text_color = (0, 0, 0)

    image = Image.new('RGB', (width, height), background_color)
    draw = ImageDraw.Draw(image)

    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
        label_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        text_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    except:
        title_font = ImageFont.load_default()
        label_font = ImageFont.load_default()
        text_font = ImageFont.load_default()

    y_position = 50
    line_height = 40

    draw.text((width // 2, y_position), "APPLICATION FORM", font=title_font, fill=text_color, anchor="mt")
    y_position += 80

    draw.line([(50, y_position), (width - 50, y_position)], fill=text_color, width=2)
    y_position += 30

    form_data = [
        ("Full Name:", "John Michael Smith"),
        ("Email Address:", "john.smith@example.com"),
        ("Phone Number:", "+1-555-123-4567"),
        ("Date of Birth:", "01/15/1990"),
        ("Address:", "123 Main Street, New York, NY 10001"),
        ("ID Number:", "123456789"),
        ("Gender:", "Male"),
        ("Nationality:", "American"),
        ("Occupation:", "Software Engineer"),
        ("Marital Status:", "Single"),
    ]

    for label, value in form_data:
        draw.text((70, y_position), label, font=label_font, fill=text_color)
        draw.text((320, y_position), value, font=text_font, fill=text_color)
        y_position += line_height

    y_position += 20
    draw.line([(50, y_position), (width - 50, y_position)], fill=text_color, width=2)
    y_position += 30

    draw.text((70, y_position), "Signature:", font=label_font, fill=text_color)
    y_position += 60
    draw.line([(320, y_position), (width - 70, y_position)], fill=text_color, width=1)

    y_position += 40
    draw.text((70, y_position), "Date:", font=label_font, fill=text_color)
    draw.text((320, y_position), "12/26/2024", font=text_font, fill=text_color)

    os.makedirs("samples", exist_ok=True)
    image.save(filename)
    print(f"Sample form created: {filename}")


def create_registration_form(filename="samples/sample_form_2.jpg"):
    width, height = 800, 900
    background_color = (255, 255, 255)
    text_color = (0, 0, 0)

    image = Image.new('RGB', (width, height), background_color)
    draw = ImageDraw.Draw(image)

    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
        label_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        text_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    except:
        title_font = ImageFont.load_default()
        label_font = ImageFont.load_default()
        text_font = ImageFont.load_default()

    y_position = 50
    line_height = 40

    draw.text((width // 2, y_position), "REGISTRATION FORM", font=title_font, fill=text_color, anchor="mt")
    y_position += 80

    draw.line([(50, y_position), (width - 50, y_position)], fill=text_color, width=2)
    y_position += 30

    form_data = [
        ("Full Name:", "Jane Elizabeth Doe"),
        ("Email:", "jane.doe@company.com"),
        ("Contact:", "(555) 987-6543"),
        ("Date:", "12/25/2023"),
        ("Street:", "456 Oak Avenue, Apt 2B"),
        ("City:", "Los Angeles"),
        ("State:", "CA"),
        ("Zip Code:", "90001"),
    ]

    for label, value in form_data:
        draw.text((70, y_position), label, font=label_font, fill=text_color)
        draw.text((280, y_position), value, font=text_font, fill=text_color)
        y_position += line_height

    os.makedirs("samples", exist_ok=True)
    image.save(filename)
    print(f"Sample form created: {filename}")


if __name__ == "__main__":
    print("Generating sample forms...")
    create_sample_form()
    create_registration_form()
    print("Done! Sample forms are ready in the 'samples/' directory.")
