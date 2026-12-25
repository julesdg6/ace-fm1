"""Test the design system theme module."""
import sys
sys.path.insert(0, '/home/julesd/Work/ace_fm1')

from gui_dpg.theme import COLORS, FONTS, SPACING, get_color, hex_to_rgb

# Test color conversion
print("Testing color palette...")
for name in ['background', 'text_primary', 'accent_primary']:
    rgb = get_color(name)
    print(f"  {name}: {COLORS[name]} -> RGB{rgb}")

# Test typography scale
print("\nTesting typography scale...")
for key, font in FONTS.items():
    print(f"  {key}: {font}")

# Test spacing system
print("\nTesting spacing system (8pt grid)...")
for key, value in SPACING.items():
    assert value % 4 == 0, f"{key} spacing {value} not multiple of 4"
    print(f"  {key}: {value}px")

# Test hex conversion
print("\nTesting hex to RGB conversion...")
test_cases = [
    ('#0d0d0d', (13, 13, 13)),
    ('#e0e0e0', (224, 224, 224)),
    ('#3b82f6', (59, 130, 246)),
]
for hex_color, expected in test_cases:
    result = hex_to_rgb(hex_color)
    assert result == expected, f"{hex_color}: expected {expected}, got {result}"
    print(f"  ✓ {hex_color} -> {result}")

print("\n✅ All theme tests passed!")