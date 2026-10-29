import os
import json
import requests
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

# ---------------- CONFIGURATION ---------------- #
PITCH_JSON_PATH = "./episode_pitch.json"
FACE_LIBRARY_DIR = "./Face_Library" # Folder containing transparent PNGs of you (e.g., Shocked.png, Analytical.png)
OUTPUT_DIR = "./final_exports"
FONT_PATH = "./fonts/Cairo-Black.ttf" # A bold, modern Arabic font
CANVAS_SIZE = (1280, 720) # Standard YouTube thumbnail size

class GraphicDesignAgent:
    def __init__(self):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        print("Graphic Design Agent Initialized.")

    def generate_background_image(self, prompt, output_path):
        """
        Calls an Image Generation API (e.g., OpenAI DALL-E 3 or Stability AI).
        For this script, we assume you have a generated/downloaded background.
        In production, you'd insert your API key and request here.
        """
        print(f"Generating background for prompt: '{prompt}'...")
        # PLACEHOLDER: Load a default background if API isn't connected yet
        # background = requests.post("https://api.openai.com/v1/images/generations", ...)
        bg = Image.new('RGB', CANVAS_SIZE, color=(20, 20, 30)) # Dark fallback background
        bg.save(output_path)
        return bg

    def render_arabic_text(self, text):
        """Reshapes Arabic letters to connect properly and fixes RTL direction."""
        reshaped_text = arabic_reshaper.reshape(text)
        bidi_text = get_display(reshaped_text)
        return bidi_text

    def compose_thumbnail(self, pitch_data):
        concept = pitch_data["thumbnail_concept"]
        bg_prompt = concept["background_visual_prompt"]
        expression = concept["host_expression_required"]
        text_hook = concept["arabic_text_hook"]

        print(f"\n[DESIGNING] Assembling Thumbnail for: {pitch_data['company_or_case_study']}")

        # 1. Background
        bg_path = os.path.join(OUTPUT_DIR, "temp_bg.png")
        background = self.generate_background_image(bg_prompt, bg_path)
        
        # 2. Add Host Face
        face_path = os.path.join(FACE_LIBRARY_DIR, f"{expression}.png")
        if os.path.exists(face_path):
            face_img = Image.open(face_path).convert("RGBA")
            # Resize face to fit the right side of the thumbnail (approx 600px high)
            face_img.thumbnail((800, 650), Image.Resampling.LANCZOS)
            # Paste face on the bottom right
            face_x = CANVAS_SIZE[0] - face_img.width - 50
            face_y = CANVAS_SIZE[1] - face_img.height
            background.paste(face_img, (face_x, face_y), face_img)
            print(f"- Applied '{expression}' face from library.")
        else:
            print(f"[!] Warning: Face image '{expression}.png' not found in {FACE_LIBRARY_DIR}.")

        # 3. Add Typography
        draw = ImageDraw.Draw(background)
        try:
            font = ImageFont.truetype(FONT_PATH, 110)
        except IOError:
            print(f"[!] Warning: Font not found at {FONT_PATH}. Using default.")
            font = ImageFont.load_default()

        # Format Arabic Text
        arabic_hook_display = self.render_arabic_text(text_hook)
        
        # Add a subtle text shadow for contrast
        text_position = (80, CANVAS_SIZE[1] // 2 - 80)
        shadow_position = (text_position[0] + 5, text_position[1] + 5)
        
        draw.text(shadow_position, arabic_hook_display, font=font, fill=(0, 0, 0)) # Shadow
        draw.text(text_position, arabic_hook_display, font=font, fill=(255, 204, 0)) # Yellow Text
        
        print(f"- Applied Arabic Typography: {text_hook}")

        # 4. Export Final Thumbnail
        final_path = os.path.join(OUTPUT_DIR, "thumbnail_final.jpg")
        background.convert("RGB").save(final_path, quality=95)
        print(f"[SUCCESS] Thumbnail exported to: {final_path}")

    def execute(self):
        with open(PITCH_JSON_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        # Select the approved pitch (assuming it's the first one for this run)
        approved_pitch = data["proposed_pitches"][0]
        self.compose_thumbnail(approved_pitch)

if __name__ == "__main__":
    designer = GraphicDesignAgent()
    designer.execute()