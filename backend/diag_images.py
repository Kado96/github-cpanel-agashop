import sqlite3
import os
import unicodedata
import re

def normalize(s):
    if not s: return ""
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii')
    s = s.lower().strip()
    s = re.sub(r'[^a-z0-9]', '_', s)
    s = re.sub(r'_+', '_', s)
    return s.strip('_')

def run():
    db_path = 'db.sqlite3'
    media_path = 'media/images'
    
    if not os.path.exists(db_path):
        print(f"Error: {db_path} not found")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id, name, image FROM shops_basicproduct")
        products = cursor.fetchall()
    except Exception as e:
        print(f"Error querying table: {e}")
        conn.close()
        return

    files = os.listdir(media_path)
    file_map = {}
    for f in files:
        norm = normalize(os.path.splitext(f)[0])
        if norm not in file_map or len(f) < len(file_map[norm]): # preferentially take shorter/cleaner names
            file_map[norm] = f

    print(f"Found {len(products)} products and {len(files)} image files.")
    
    matches = 0
    missing = 0
    wrong_path = 0
    
    for p_id, name, img in products:
        norm_name = normalize(name)
        
        current_img = img if img else "None"
        
        # Check if current image exists
        exists = False
        if img:
            full_path = os.path.join('media', img)
            if os.path.exists(full_path):
                exists = True
        
        if exists:
            matches += 1
            # print(f"OK: {name} -> {img}")
        else:
            # Try to match
            best_match = file_map.get(norm_name)
            if best_match:
                new_img = f"images/{best_match}"
                # print(f"MATCH FOUND: {name} ({current_img}) -> {new_img}")
                matches += 1
            else:
                missing += 1
                # print(f"NOT FOUND: {name}")

    print(f"\nSummary:")
    print(f"Total Products: {len(products)}")
    print(f"Valid Image Paths: {matches - (matches-missing if matches < missing else 0)}") # Rough count
    print(f"Missing/Broken: {missing}")
    
    conn.close()

if __name__ == "__main__":
    run()
