

from PIL import Image, ImageDraw, ImageFont
import os

# Create output directory if it doesn't exist
output_dir = "static"
os.makedirs(output_dir, exist_ok=True)

# Create a new image with dark gradient
width, height = 1200, 627
image = Image.new("RGB", (width, height), color="#1E1E1E")
draw = ImageDraw.Draw(image)

# Simulate gradient by drawing rectangles
for y in range(height):
    r = 30 + (y * (55 - 30) // height)  # Gradient from #1E1E1E to #374151
    g = 41 + (y * (65 - 41) // height)
    b = 55 + (y * (81 - 55) // height)
    draw.line([(0, y), (width, y)], fill=(r, g, b))

# Add title text
try:
    font_title = ImageFont.truetype("arial.ttf", 60)
except:
    font_title = ImageFont.load_default()
draw.text((50, 100), "Patient Record System", fill="#F3F4F6", font=font_title)

# Add subtitle text
try:
    font_subtitle = ImageFont.truetype("arial.ttf", 30)
except:
    font_subtitle = ImageFont.load_default()
draw.text((50, 200), "Built with FastAPI & Streamlit", fill="#E0E0E0", font=font_subtitle)

# Add tagline
try:
    font_tagline = ImageFont.truetype("arial.ttf", 20)
except:
    font_tagline = ImageFont.load_default()
draw.text((50, 260), "Responsive UI with Tailwind CSS", fill="#B0B0B0", font=font_tagline)

# Add branding
draw.text((50, 580), "By Harkirat Singh", fill="#4A90E2", font=font_tagline)

# Draw a simple medical cross icon
draw.line([(1000, 200), (1000, 300)], fill="#4A90E2", width=10)
draw.line([(950, 250), (1050, 250)], fill="#4A90E2", width=10)

# Save the image
output_path = os.path.join(output_dir, "linkedin_thumbnail.png")
image.save(output_path)
print(f"Thumbnail saved to {output_path}")
