import os
import random
import hashlib
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont
import numpy as np

# -------------------------- CONFIGURATION --------------------------
INPUT_FOLDER = "./data/original_images"      # Folder with your original images
OUTPUT_FOLDER = "./data/modified_images"     # Where modified images will be saved
LOG_FILE = "./data/logs/modifications.log"   # Log file

# Control how many modifications per image
# Options:
#   Positive integer (e.g. 1, 2, 3) → exactly that many
#   0 or negative → random number between 1 and 3
NUM_MODIFICATIONS = 2  # ←←← CHANGE THIS VALUE TO CONTROL BEHAVIOR

# Supported image extensions
EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}

# Create output folder if it doesn't exist
Path(OUTPUT_FOLDER).mkdir(parents=True, exist_ok=True)

# Open log file (overwrite if exists)
with open(LOG_FILE, 'w') as log:
    log.write("original_filename\tmodified_filename\tmodification_type\tdetails\n")

# List to store log entries temporarily (then write all at once)
log_entries = []

# -------------------------- MODIFICATION FUNCTIONS --------------------------
def random_crop(img):
    width, height = img.size
    # Crop between 80% and 100% of original size, randomly positioned
    crop_ratio = random.uniform(0.8, 1.0)
    new_width = int(width * crop_ratio)
    new_height = int(height * crop_ratio)
    
    left = random.randint(0, width - new_width)
    top = random.randint(0, height - new_height)
    right = left + new_width
    bottom = top + new_height
    
    cropped = img.crop((left, top, right, bottom))
    return cropped.resize((width, height), Image.LANCZOS), f"random_crop (resized back to original)"

def gaussian_blur(img):
    radius = random.uniform(0.5, 2.5)
    return img.filter(ImageFilter.GaussianBlur(radius=radius)), f"gaussian_blur radius={radius:.2f}"

def adjust_brightness_contrast(img):
    brightness_factor = random.uniform(0.7, 1.3)
    contrast_factor = random.uniform(0.7, 1.3)
    
    enhancer = ImageEnhance.Brightness(img)
    img = enhancer.enhance(brightness_factor)
    
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(contrast_factor)
    
    return img, f"brightness x{brightness_factor:.2f}, contrast x{contrast_factor:.2f}"

def add_noise(img):
    img_array = np.array(img)
    noise = np.random.normal(0, random.uniform(5, 25), img_array.shape)
    noisy = np.clip(img_array + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(noisy), f"gaussian_noise std={noise.std():.1f}"

def jpeg_compression(img):
    quality = random.randint(30, 90)
    # Use a buffer to save with quality
    from io import BytesIO
    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=quality, optimize=True)
    buffer.seek(0)
    return Image.open(buffer), f"JPEG_compression quality={quality}"

def slight_rotation(img):
    angle = random.uniform(-15, 15)
    # Expand to avoid corner cropping
    rotated = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    # Resize back to original dimensions
    return rotated.resize(img.size, Image.LANCZOS), f"rotation {angle:+.1f} degrees (resized back)"

def channel_swap(img):
    # Possible channel permutations (excluding original RGB)
    permutations = [
        (0, 1, 2),  # RGB (original - skip)
        (0, 2, 1),  # RBG
        (1, 0, 2),  # GRB
        (1, 2, 0),  # GBR
        (2, 0, 1),  # BRG
        (2, 1, 0),  # BGR
    ]
    # Randomly pick one of the 5 non-original swaps
    r, g, b = random.choice(permutations[1:])
    
    # Split and merge channels
    channels = img.split()
    swapped = Image.merge("RGB", (channels[r], channels[g], channels[b]))
    
    perm_names = ['R', 'G', 'B']
    new_order = f"{perm_names[r]}{perm_names[g]}{perm_names[b]}"
    return swapped, f"channel_swap RGB → {new_order}"

def grayscale_conversion(img):
    # Convert to grayscale, then back to RGB (so shape/format remains consistent)
    gray = img.convert("L")
    return gray.convert("RGB"), "grayscale_conversion (converted to gray and back to RGB)"

def horizontal_flip(img):
    return img.transpose(Image.FLIP_LEFT_RIGHT), "horizontal_flip"

def overlay_text(img):
    draw = ImageDraw.Draw(img, "RGBA")
    
    # Random short text (like a watermark)
    texts = ["© 2025", "Sample", "Watermark", "Test Image", "Confidential", "Demo", "XYZ Corp", "Photo"]
    text = random.choice(texts)
    
    # Try to use a default font; fall back to basic if not available
    try:
        font = ImageFont.truetype("arial.ttf", 36)  # Common on Windows
    except IOError:
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 36)  # Linux
        except IOError:
            font = ImageFont.load_default()  # Fallback
    
    # Random position: one of the four corners
    corner = random.choice(["top-left", "top-right", "bottom-left", "bottom-right"])
    padding = 20
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    width, height = img.size
    if corner == "top-left":
        pos = (padding, padding)
    elif corner == "top-right":
        pos = (width - text_width - padding, padding)
    elif corner == "bottom-left":
        pos = (padding, height - text_height - padding)
    else:  # bottom-right
        pos = (width - text_width - padding, height - text_height - padding)
    
    # Semi-transparent white text with black outline for visibility
    outline_color = (0, 0, 0, 200)
    fill_color = (255, 255, 255, 180)
    
    # Draw outline
    for adj in range(-2, 3):
        for adj2 in range(-2, 3):
            if adj != 0 or adj2 != 0:
                draw.text((pos[0] + adj, pos[1] + adj2), text, font=font, fill=outline_color)
    # Draw main text
    draw.text(pos, text, font=font, fill=fill_color)
    
    return img, f"overlay_text '{text}' at {corner}"

# -------------------------- MAIN PROCESSING --------------------------
# List of (function, name) tuples
MODIFICATIONS = [
    (random_crop, "random_crop"),
    (gaussian_blur, "gaussian_blur"),
    (adjust_brightness_contrast, "bright_contrast"),
    (add_noise, "add_noise"),
    (jpeg_compression, "jpeg_compression"),
    (slight_rotation, "slight_rotation"),
    (channel_swap, "channel_swap"),
    (grayscale_conversion, "grayscale"),
    (horizontal_flip, "horizontal_flip"),
    (overlay_text, "overlay_text"),
]

print(f"Processing images from '{INPUT_FOLDER}'...")
print(f"Applying up to {NUM_MODIFICATIONS if NUM_MODIFICATIONS > 0 else '1-3 random'} modifications per image\n")

for filename in os.listdir(INPUT_FOLDER):
    ext = Path(filename).suffix.lower()
    if ext not in EXTENSIONS:
        continue
    
    original_path = Path(INPUT_FOLDER) / filename
    try:
        img = Image.open(original_path).convert("RGB")
    except Exception as e:
        print(f"Could not open {filename}: {e}")
        continue

    # Determine how many modifications to apply
    if NUM_MODIFICATIONS > 0:
        n_mods = NUM_MODIFICATIONS
    else:
        n_mods = random.randint(1, 3)

    # Shuffle the list and take the first n_mods (no repeats per image)
    available_mods = MODIFICATIONS.copy()
    random.shuffle(available_mods)
    selected_mods = available_mods[:n_mods]
    
    applied_descriptions = []
    
    current_img = img
    for mod_func, mod_name in selected_mods:
        current_img, desc = mod_func(current_img)
        applied_descriptions.append(desc)
   
    # # Randomly choose one modification
    # mod_func = random.choice(modification_functions)
    # modified_img, description = mod_func(img)
    
    # Create new filename
    base_name = Path(filename).stem
    new_filename = f"{base_name}_mod_{len(log_entries):04d}.jpg"
    output_path = Path(OUTPUT_FOLDER) / new_filename
    
    # Save as JPEG (common format, good for testing robustness)
    # modified_img.save(output_path, "JPEG", quality=95)
    current_img.save(output_path, "JPEG", quality=95)
    
    # Log the change
    # log_entries.append(f"{filename}\t{new_filename}\t{mod_func.__name__}\t{description}")
    
    # print(f"Created: {new_filename} ← {description}")

    # Log: all modifications joined with " | "
    full_log = " | ".join(applied_descriptions)
    log_entries.append(f"{filename}\t{new_filename}\t{full_log}")
    
    print(f"Created: {new_filename} ← [{len(applied_descriptions)} mods] {full_log}")

# Write all logs at once
with open(LOG_FILE, 'a') as log:
    for entry in log_entries:
        log.write(entry + "\n")

print(f"\nDone! Modified images saved to '{OUTPUT_FOLDER}'")
print(f"Log written to '{LOG_FILE}'")
print(f"Total images processed: {len(log_entries)}")