"""
GiggleMart Image Generator
Generates all missing product and category images as beautiful PNG files.
Uses only Python stdlib + Pillow (no external fonts needed).
"""
import os
import math

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False
    print("Pillow not installed. Installing...")
    os.system("py -m pip install Pillow")
    from PIL import Image, ImageDraw, ImageFont

IMAGES_DIR = os.path.join(os.path.dirname(__file__), "static", "images")
os.makedirs(IMAGES_DIR, exist_ok=True)

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

def make_gradient_bg(draw, width, height, color1_hex, color2_hex):
    c1 = hex_to_rgb(color1_hex)
    c2 = hex_to_rgb(color2_hex)
    for y in range(height):
        t = y / height
        color = lerp_color(c1, c2, t)
        draw.line([(0, y), (width, y)], fill=color)

def draw_circle(draw, cx, cy, r, color, alpha=30):
    """Draw a soft decorative circle."""
    # Use RGBA-like approach — approximate with lighter fill
    r_color = tuple(min(255, int(c + (255 - c) * (alpha / 100))) for c in color)
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=r_color)

def make_product_image(filename, title, subtitle, color1, color2, size=(600, 600)):
    """Create a styled product placeholder image."""
    img = Image.new("RGB", size, (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Gradient background
    make_gradient_bg(draw, size[0], size[1], "#f8fafc", "#f1f5f9")
    
    # Large center circle (product backdrop)
    center_x, center_y = size[0] // 2, size[1] // 2
    c1 = hex_to_rgb(color1)
    c2 = hex_to_rgb(color2)
    
    # Draw concentric faint circles for depth
    for r, alpha in [(230, 10), (190, 20), (150, 35)]:
        outer = lerp_color(c1, (255,255,255), 0.85)
        draw.ellipse([center_x-r, center_y-r, center_x+r, center_y+r], fill=outer)
    
    # Draw main product color circle
    main_c = lerp_color(c1, (255,255,255), 0.75)
    draw.ellipse([center_x-120, center_y-120, center_x+120, center_y+120], fill=main_c, outline=lerp_color(c1, (255,255,255), 0.4), width=2)
    
    # Draw product icon text in center
    try:
        font_large = ImageFont.truetype("arial.ttf", 52)
        font_med = ImageFont.truetype("arial.ttf", 22)
        font_small = ImageFont.truetype("arial.ttf", 16)
    except:
        font_large = ImageFont.load_default()
        font_med = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # Draw title at bottom
    title_y = size[1] - 120
    draw.rectangle([20, title_y - 10, size[0]-20, title_y + 60], fill=lerp_color(c1, (255,255,255), 0.9), outline=lerp_color(c1, (255,255,255), 0.5))
    
    # Title text - centered
    try:
        bbox = draw.textbbox((0,0), title, font=font_med)
        text_w = bbox[2] - bbox[0]
        draw.text(((size[0] - text_w) // 2, title_y + 5), title, fill=hex_to_rgb(color1), font=font_med)
    except:
        draw.text((size[0]//2 - 60, title_y + 5), title, fill=hex_to_rgb(color1))
    
    try:
        bbox2 = draw.textbbox((0,0), subtitle, font=font_small)
        text_w2 = bbox2[2] - bbox2[0]
        draw.text(((size[0] - text_w2) // 2, title_y + 35), subtitle, fill=hex_to_rgb(color2), font=font_small)
    except:
        draw.text((size[0]//2 - 40, title_y + 35), subtitle, fill=hex_to_rgb(color2))
    
    # Corner brand tag
    draw.rectangle([0, 0, 170, 36], fill=hex_to_rgb(color1))
    try:
        draw.text((10, 8), "GiggleMart Premium", fill=(255, 255, 255), font=font_small)
    except:
        draw.text((10, 8), "GiggleMart Premium", fill=(255, 255, 255))
    
    img.save(os.path.join(IMAGES_DIR, filename), "PNG", quality=95)
    print(f"  ✓ Created: {filename}")

def make_category_image(filename, title, color1, color2, size=(500, 400)):
    """Create a styled category banner image."""
    img = Image.new("RGB", size, (255, 255, 255))
    draw = ImageDraw.Draw(img)

    c1 = hex_to_rgb(color1)
    c2 = hex_to_rgb(color2)
    
    # Full gradient background
    make_gradient_bg(draw, size[0], size[1], color1, color2)
    
    # Decorative circles
    draw_circle(draw, -30, -30, 180, (255,255,255))
    draw_circle(draw, size[0]+30, size[1]+30, 200, (255,255,255))
    draw_circle(draw, size[0]//2, size[1]//2, 130, (255,255,255))
    
    # White-ish semi transparent center panel
    panel_c = lerp_color((255,255,255), c1, 0.15)
    draw.rounded_rectangle([size[0]//2-140, size[1]//2-70, size[0]//2+140, size[1]//2+70], radius=20, fill=panel_c)
    
    # Text
    try:
        font_big = ImageFont.truetype("arial.ttf", 34)
        font_sm = ImageFont.truetype("arial.ttf", 14)
    except:
        font_big = ImageFont.load_default()
        font_sm = ImageFont.load_default()
    
    # Center title
    try:
        bbox = draw.textbbox((0,0), title, font=font_big)
        text_w = bbox[2] - bbox[0]
        draw.text(((size[0]-text_w)//2, size[1]//2 - 30), title, fill=(255,255,255), font=font_big)
    except:
        draw.text((size[0]//2 - 60, size[1]//2 - 30), title, fill=(255,255,255))
    
    try:
        sub = "Shop Now →"
        bbox2 = draw.textbbox((0,0), sub, font=font_sm)
        text_w2 = bbox2[2] - bbox2[0]
        draw.text(((size[0]-text_w2)//2, size[1]//2 + 20), sub, fill=(255,255,255), font=font_sm)
    except:
        draw.text((size[0]//2 - 30, size[1]//2 + 20), "Shop Now", fill=(255,255,255))
    
    img.save(os.path.join(IMAGES_DIR, filename), "PNG", quality=95)
    print(f"  ✓ Created: {filename}")

def make_promo_banner(filename, size=(900, 400)):
    """Create a wide promotional banner."""
    img = Image.new("RGB", size, (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Deep green gradient
    make_gradient_bg(draw, size[0], size[1], "#064e3b", "#065f46")
    
    # Decorative circles
    c_light = (16, 185, 129)
    for cx, cy, r in [(750, 50, 200), (850, 350, 150), (100, 350, 100)]:
        circ_c = lerp_color(c_light, (255,255,255), 0.1)
        draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=circ_c, outline=None)
    
    try:
        font_title = ImageFont.truetype("arialbd.ttf", 48)
        font_sub = ImageFont.truetype("arial.ttf", 20)
        font_tag = ImageFont.truetype("arial.ttf", 14)
    except:
        font_title = ImageFont.load_default()
        font_sub = font_title
        font_tag = font_title
    
    # Tag pill
    draw.rounded_rectangle([60, 60, 220, 88], radius=14, fill=(16, 185, 129))
    try:
        draw.text((75, 66), "LIMITED OFFER", fill=(255,255,255), font=font_tag)
    except:
        draw.text((75, 66), "LIMITED OFFER", fill=(255,255,255))
    
    # Main text
    try:
        draw.text((60, 110), "Sound System", fill=(255, 255, 255), font=font_title)
        draw.text((60, 170), "Aero Series", fill=(16, 185, 129), font=font_title)
        draw.text((60, 240), "Pure sound, smart tech. Up to 40% off.", fill=(209, 250, 229), font=font_sub)
    except:
        draw.text((60, 110), "Sound System Aero", fill=(255,255,255))
    
    # Shop button shape
    draw.rounded_rectangle([60, 290, 230, 330], radius=20, fill=(255,255,255))
    try:
        draw.text((100, 302), "Explore Now →", fill=(6, 78, 59), font=font_sub)
    except:
        draw.text((100, 302), "Explore Now", fill=(6, 78, 59))
    
    img.save(os.path.join(IMAGES_DIR, filename), "PNG", quality=95)
    print(f"  ✓ Created: {filename}")

# ─── Generate all images ────────────────────────────────────────────────────
print("\n🎨 Generating product images...")

# Products that still need images (yoga mat, chair, watch)
make_product_image("yoga_mat_1.jpg", "Premium TPE Yoga Mat", "Non-Slip 6mm Thickness", "#7c3aed", "#5b21b6")
make_product_image("chair_1.jpg", "Ergonomic Mesh Chair", "Lumbar Support & 3D Armrests", "#0ea5e9", "#0369a1")
make_product_image("chair_2.jpg", "Ergonomic Mesh Chair", "Side View — Premium Build", "#0ea5e9", "#0369a1")
make_product_image("watch_1.jpg", "Aero Chronograph Smartwatch", "AMOLED · HRM · 7-Day Battery", "#f59e0b", "#d97706")

print("\n🗂️ Generating category images...")

categories = [
    ("cat_electronics.jpg", "Electronics", "#2563eb", "#1d4ed8"),
    ("cat_fashion.jpg",     "Fashion",     "#ec4899", "#be185d"),
    ("cat_home.jpg",        "Home & Kitchen", "#f59e0b", "#d97706"),
    ("cat_beauty.jpg",      "Beauty",      "#10b981", "#047857"),
    ("cat_books.jpg",       "Books",       "#8b5cf6", "#6d28d9"),
    ("cat_sports.jpg",      "Sports",      "#ef4444", "#b91c1c"),
    ("cat_grocery.jpg",     "Grocery",     "#16a34a", "#15803d"),
    ("cat_toys.jpg",        "Toys",        "#f97316", "#ea580c"),
    ("cat_furniture.jpg",   "Furniture",   "#78716c", "#57534e"),
    ("cat_accessories.jpg", "Accessories", "#6366f1", "#4338ca"),
]

for fname, title, c1, c2 in categories:
    make_category_image(fname, title, c1, c2)

print("\n🖼️ Generating promotional banner...")
make_promo_banner("promo_banner.jpg")

print("\n✅ All images generated successfully!")
print(f"   Location: {IMAGES_DIR}")
