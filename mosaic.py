import random
from PIL import Image
import json
import os

#--- Configuration ---
CARD_IMAGE = "card.png"
MAPPING_FILE = "mapping.json"
TILE_SIZE = 64
OUTPUT_IMAGE = "birthday_card.png"

#--- Helpers ---
def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def load_mapping(file_path):
    with open(file_path, 'r') as f:
        raw = json.load(f)
    return {hex_to_rgb(k): v for k, v in raw.items()}

def prepare_tile(image_path, size):
    img = Image.open(image_path).convert("RGB")
    
    w, h = img.size
    min_side = min(w, h)
    
    #center crop
    left = (w - min_side) // 2
    top = (h - min_side) // 2
    img = img.crop((left, top, left + min_side, top + min_side))
    
    return img.resize((size, size), Image.NEAREST)

#--- Main Function ---
def main():
    card = Image.open(CARD_IMAGE).convert("RGB")
    mapping = load_mapping(MAPPING_FILE)
    
    card_width, card_height = card.size
    output = Image.new("RGB", (card_width * TILE_SIZE, card_height * TILE_SIZE))
    
    #cache prepared tiles so we don't reload the same photo multiple times
    tile_cache = {}
    # colors_in_hex = set()
    
    for y in range(card_height):
        for x in range(card_width):
            pixel_color = card.getpixel((x, y))
            if pixel_color not in mapping:
                # colors_in_hex.add(f"#{pixel_color[0]:02x}{pixel_color[1]:02x}{pixel_color[2]:02x}")
                raise ValueError(f"Color {pixel_color} at position ({x}, {y}) not found in mapping.")
            
            if isinstance(mapping[pixel_color], list):
                photo_path = random.choice(mapping[pixel_color])
            else:
                photo_path = mapping[pixel_color]
            
            if photo_path not in tile_cache:
                tile_cache[photo_path] = prepare_tile(photo_path, TILE_SIZE)
            
            tile = tile_cache[photo_path]
            output.paste(tile, (x * TILE_SIZE, y * TILE_SIZE))
    
    # print(f"Colors in hex not found in mapping: {colors_in_hex}")
    
    output.save(OUTPUT_IMAGE)
    print(f"Saved mosaic image as {OUTPUT_IMAGE}")
    
if __name__ == "__main__":
    main()