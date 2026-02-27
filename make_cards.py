import os

OUTPUT_DIR = "cards"
WIDTH = 150*1.5
HEIGHT = 230*1.5
MARGIN = 15  # White spacing around the card

# Content area dimensions
CONTENT_X = MARGIN
CONTENT_Y = MARGIN
CONTENT_W = WIDTH - (2 * MARGIN)
CONTENT_H = HEIGHT - (2 * MARGIN)

# Colors
COLOR_RED = "#D40000"
COLOR_BLACK = "#000000"
COLOR_WHITE = "#FFFFFF"
COLOR_BORDER = "#000000"

# Suit Definitions
SUITS = {
    "hearts": {
        "color": COLOR_RED,
        "def": f'<path id="suit" d="M 0 -15 C -15 -30 -30 -15 -15 0 L 0 15 L 15 0 C 30 -15 15 -30 0 -15 Z" fill="{COLOR_RED}" />'
    },
    "diamonds": {
        "color": COLOR_RED,
        "def": f'<path id="suit" d="M 0 -18 L 13 0 L 0 18 L -13 0 Z" fill="{COLOR_RED}" />'
    },
    "clubs": {
        "color": COLOR_BLACK,
        "def": f'<g id="suit" fill="{COLOR_BLACK}"><circle cx="0" cy="-12" r="7" /><circle cx="-9" cy="2" r="7" /><circle cx="9" cy="2" r="7" /><path d="M 0 2 L -5 18 L 5 18 Z" /></g>'
    },
    "spades": {
        "color": COLOR_BLACK,
        "def": f'<g id="suit" fill="{COLOR_BLACK}"><path d="M 0 15 C -15 30 -30 15 -15 0 L 0 -15 L 15 0 C 30 15 15 30 0 15 Z" /><path d="M 0 10 L -8 22 L 8 22 Z" /></g>'
    }
}

def get_pip_coords(rank, w, h):
    """
    Returns a list of (x, y) tuples for pip locations based on card rank.
    Coordinates are normalized (0 to 1) relative to the content area.
    """
    # Grid columns
    left = 0.25
    right = 0.75
    center = 0.5
    
    # Grid rows
    top = 0.2
    bottom = 0.8
    mid = 0.5
    mid_top = 0.35
    mid_bot = 0.65
    
    # Specific layouts for 9 and 10 which use 4-row spacing
    row1 = 0.2
    row2 = 0.4
    row3 = 0.6
    row4 = 0.8

    pips = []
    
    if rank == 1: # Ace
        pips.append((center, mid))
    elif rank == 2:
        pips.extend([(center, top), (center, bottom)])
    elif rank == 3:
        pips.extend([(center, top), (center, mid), (center, bottom)])
    elif rank == 4:
        pips.extend([(left, top), (right, top), (left, bottom), (right, bottom)])
    elif rank == 5:
        pips.extend([(left, top), (right, top), (left, bottom), (right, bottom), (center, mid)])
    elif rank == 6:
        pips.extend([(left, top), (right, top), (left, mid), (right, mid), (left, bottom), (right, bottom)])
    elif rank == 7:
        pips.extend([(left, top), (right, top), (left, mid), (right, mid), (left, bottom), (right, bottom)])
        pips.append((center, 0.35)) # Extra pip between top and mid
    elif rank == 8:
        pips.extend([(left, top), (right, top), (left, mid), (right, mid), (left, bottom), (right, bottom)])
        pips.extend([(center, 0.35), (center, 0.65)])
    elif rank == 9:
        # 4 on left, 4 on right, 1 in center
        pips.extend([(left, row1), (right, row1), (left, row2), (right, row2), 
                     (left, row3), (right, row3), (left, row4), (right, row4)])
        pips.append((center, mid))
    elif rank == 10:
        # 4 on left, 4 on right, 2 in center
        pips.extend([(left, row1), (right, row1), (left, row2), (right, row2), 
                     (left, row3), (right, row3), (left, row4), (right, row4)])
        pips.extend([(center, 0.3), (center, 0.7)])
        
    return pips

def generate_card_svg(rank_str, value_int, suit_name, suit_data, filename):
    svg_content = []
    
    # 1. Header
    svg_content.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}">')
    
    # 2. Background (Rectangle with Margin)
    #svg_content.append(f'<rect x="{CONTENT_X}" y="{CONTENT_Y}" width="{CONTENT_W}" height="{CONTENT_H}" fill="{COLOR_WHITE}" stroke="{COLOR_BORDER}" stroke-width="2"/>')
    
    # 3. Define the Suit Symbol for reuse
    svg_content.append('<defs>')
    svg_content.append(suit_data['def'])
    svg_content.append('</defs>')

    # 4. Draw Corner Ranks (Top-Left)
    # Letter/Number
    svg_content.append(f'<text x="{CONTENT_X + 20}" y="{CONTENT_Y + 30}" font-family="Arial, sans-serif" font-weight="bold" font-size="50" fill="{suit_data["color"]}" text-anchor="middle">{rank_str}</text>')
    # Small Suit
    svg_content.append(f'<use href="#suit" x="{CONTENT_X + 20}" y="{CONTENT_Y + 75}" transform="scale(0.8) translate(5, 5)" />')

    # 5. Draw Corner Ranks (Bottom-Right - Rotated)
    svg_content.append(f'<g transform="rotate(180, {WIDTH/2}, {HEIGHT/2})">')
    svg_content.append(f'<text x="{CONTENT_X + 20}" y="{CONTENT_Y + 30}" font-family="Arial, sans-serif" font-weight="bold" font-size="50" fill="{suit_data["color"]}" text-anchor="middle">{rank_str}</text>')
    svg_content.append(f'<use href="#suit" x="{CONTENT_X + 20}" y="{CONTENT_Y + 75}" transform="scale(0.8) translate(5, 5)" />')
    svg_content.append('</g>')

    # 6. Draw Center Content
    if value_int <= 10:
        # Number cards: Draw pips
        pips = get_pip_coords(value_int, CONTENT_W, CONTENT_H)
        
        # Scale for Ace is larger
        scale = 2.5 if value_int == 1 else 1.0
        
        for (px, py) in pips:
            x_pos = CONTENT_X + (px * CONTENT_W)
            y_pos = CONTENT_Y + (py * CONTENT_H)
            # If pip is in bottom half, usually rotated 180 for symmetry (except Ace/Center)
            rotation = 0
            if py > 0.5 and value_int > 1:
                rotation = 180
            
            svg_content.append(f'<g transform="translate({x_pos}, {y_pos}) rotate({rotation}) scale({scale})">')
            svg_content.append('<use href="#suit" />')
            svg_content.append('</g>')
    else:
        # Face cards (J, Q, K): Draw large letter in center
        svg_content.append(f'<text x="{WIDTH/2}" y="{HEIGHT/2 + 20}" font-family="Times New Roman, serif" font-weight="bold" font-size="120" fill="{suit_data["color"]}" text-anchor="middle">{rank_str}</text>')
        # Add a border box for the face card art area
        svg_content.append(f'<rect x="{CONTENT_X + CONTENT_W*0.2}" y="{CONTENT_Y + CONTENT_H*0.2}" width="{CONTENT_W*0.6}" height="{CONTENT_H*0.6}" fill="none" stroke="{suit_data["color"]}" stroke-width="2" />')

    svg_content.append('</svg>')
    
    with open(filename, 'w') as f:
        f.write("\n".join(svg_content))
    print(f"Created {filename}")

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    ranks = [
        ("A", 1), ("2", 2), ("3", 3), ("4", 4), ("5", 5), 
        ("6", 6), ("7", 7), ("8", 8), ("9", 9), ("10", 10), 
        ("J", 11), ("Q", 12), ("K", 13)
    ]

    for suit_name, suit_data in SUITS.items():
        for rank_str, value in ranks:
            filename = os.path.join(OUTPUT_DIR, f"{suit_name}_{rank_str}.svg")
            generate_card_svg(rank_str, value, suit_name, suit_data, filename)

if __name__ == "__main__":
    main()
