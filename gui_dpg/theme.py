"""Design system for ACE-FM1 Dear PyGui UI.

Implements color palette, typography scale, and spacing constants
from UI_MIGRATION_PLAN.md following 2026 best practices.
"""

# ============================================================================
# COLOR PALETTE (Dark Theme)
# ============================================================================
# Following WCAG AA contrast ratios (4.5:1 minimum for normal text)
# Surface elevation system: lighter = higher in z-order

COLORS = {
    # Surface elevation system (lighter = higher)
    'background': '#0d0d0d',      # Base layer - darkest
    'surface_low': '#1a1a1a',     # Cards, panels
    'surface_mid': '#242424',     # Elevated elements
    'surface_high': '#2e2e2e',    # Modals, popovers
    
    # Text hierarchy (WCAG AA compliant)
    'text_primary': '#e0e0e0',    # 14pt+, main content - 13.5:1 contrast on bg
    'text_secondary': '#a0a0a0',  # 12pt, labels, hints - 7.8:1 contrast on bg
    'text_disabled': '#606060',   # Inactive states - 3.2:1 (decorative only)
    
    # Accent colors (semantic meaning)
    'accent_primary': '#3b82f6',  # Blue - primary actions, links
    'accent_success': '#10b981',  # Green - success states, confirmations
    'accent_warning': '#f59e0b',  # Amber - warnings, caution
    'accent_error': '#ef4444',    # Red - errors, destructive actions
    
    # Interactive states
    'hover': '#374151',           # Hover background (gray-700)
    'active': '#1e40af',          # Active/pressed (blue-800)
    'focus': '#60a5fa',           # Focus ring (blue-400) - visible indicator
    
    # Borders and dividers
    'border': '#374151',          # Subtle borders (gray-700)
    'divider': '#262626',         # Section dividers (darker than surface_mid)
}

# ============================================================================
# TYPOGRAPHY SCALE
# ============================================================================
# Following 8pt grid system and modern type scales
# Minimum body text: 14pt for readability
# Using Inter font family (modern, highly readable, open source)

FONTS = {
    'display': ('Inter', 24, 'bold'),    # Page titles, hero text
    'h1': ('Inter', 20, 'bold'),         # Section headers
    'h2': ('Inter', 16, 'bold'),         # Subsection headers
    'body': ('Inter', 14),               # Main content (minimum readable size)
    'caption': ('Inter', 12),            # Labels, hints, secondary info
    'small': ('Inter', 10),              # Fine print, footnotes
}

# Dear PyGui doesn't use font tuples directly - these are for reference
# When implementing, convert to DPG format: dpg.add_text(..., wrap=...)
# Font sizes in points map roughly to pixels at 96 DPI

# ============================================================================
# SPACING SYSTEM (8pt Grid)
# ============================================================================
# All spacing uses multiples of 8px for consistency and visual rhythm
# This creates predictable, balanced layouts

SPACING = {
    'xs': 4,    # Tight spacing - icon padding, compact elements
    'sm': 8,    # Small gaps - related items, button groups
    'md': 16,   # Medium spacing - standard padding, section gaps
    'lg': 24,   # Large spacing - major sections, card margins
    'xl': 32,   # Extra large - page margins, hero sections
}

# ============================================================================
# BORDER RADIUS
# ============================================================================
# Consistent corner rounding for modern look

BORDER_RADIUS = {
    'sm': 4,    # Small elements (badges, tags)
    'md': 6,    # Standard (buttons, inputs)
    'lg': 8,    # Large (cards, panels)
    'xl': 12,   # Extra large (modals, dialogs)
}

# ============================================================================
# SHADOW/ELEVATION
# ============================================================================
# Subtle shadows for depth perception (Dear PyGui may not support natively)
# Use color differences instead if shadows unavailable

ELEVATION = {
    'low': 0,       # Flat - base surfaces
    'mid': 1,       # Slight lift - cards
    'high': 2,      # Prominent - modals, popovers
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert hex color to RGB tuple for Dear PyGui.
    
    Args:
        hex_color: Color in '#RRGGBB' format
        
    Returns:
        Tuple of (R, G, B) values 0-255
    """
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def get_color(name: str) -> tuple[int, int, int]:
    """Get color by name as RGB tuple.
    
    Args:
        name: Color name from COLORS dict
        
    Returns:
        Tuple of (R, G, B) values 0-255
        
    Raises:
        KeyError: If color name not found
    """
    return hex_to_rgb(COLORS[name])


def apply_dark_theme():
    """Apply the ACE-FM1 dark theme to Dear PyGui context.
    
    Call this after dpg.create_context() and before creating widgets.
    Sets up all colors according to design system with comprehensive
    hover/active/focus states for accessibility. Also registers and
    applies a readable font at proper sizes.
    """
    import dearpygui.dearpygui as dpg
    
    # Register fonts at design-system sizes (points → pixels at 96 DPI)
    # Use Liberation Sans (available on most Linux systems) as Inter substitute
    _register_fonts(dpg)
    
    with dpg.theme() as global_theme:
        with dpg.theme_component(dpg.mvAll):
            # Window backgrounds
            dpg.add_theme_color(dpg.mvThemeCol_WindowBg, get_color('background'))
            dpg.add_theme_color(dpg.mvThemeCol_ChildBg, get_color('surface_low'))
            
            # Text colors with proper contrast ratios
            dpg.add_theme_color(dpg.mvThemeCol_Text, get_color('text_primary'))
            dpg.add_theme_color(dpg.mvThemeCol_TextDisabled, get_color('text_disabled'))
            
            # Button colors - comprehensive state coverage
            dpg.add_theme_color(dpg.mvThemeCol_Button, get_color('accent_primary'))
            dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, get_color('hover'))
            dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, get_color('active'))
            
            # Input colors with hover/active states
            dpg.add_theme_color(dpg.mvThemeCol_FrameBg, get_color('surface_mid'))
            dpg.add_theme_color(dpg.mvThemeCol_FrameBgHovered, get_color('hover'))
            dpg.add_theme_color(dpg.mvThemeCol_FrameBgActive, get_color('active'))
            
            # Borders and separators
            dpg.add_theme_color(dpg.mvThemeCol_Border, get_color('border'))
            dpg.add_theme_color(dpg.mvThemeCol_Separator, get_color('divider'))
            
            # Selection/highlight states
            dpg.add_theme_color(dpg.mvThemeCol_Header, get_color('accent_primary'))
            dpg.add_theme_color(dpg.mvThemeCol_HeaderHovered, get_color('hover'))
            dpg.add_theme_color(dpg.mvThemeCol_HeaderActive, get_color('active'))
            
            # Check button and slider states
            dpg.add_theme_color(dpg.mvThemeCol_CheckMark, get_color('accent_success'))
            dpg.add_theme_color(dpg.mvThemeCol_SliderGrab, get_color('accent_primary'))
            dpg.add_theme_color(dpg.mvThemeCol_SliderGrabActive, get_color('active'))
            
            # Tab states
            dpg.add_theme_color(dpg.mvThemeCol_Tab, get_color('surface_mid'))
            dpg.add_theme_color(dpg.mvThemeCol_TabHovered, get_color('hover'))
            dpg.add_theme_color(dpg.mvThemeCol_TabActive, get_color('accent_primary'))
            
            # Scrollbar states
            dpg.add_theme_color(dpg.mvThemeCol_ScrollbarBg, get_color('surface_low'))
            dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrab, get_color('border'))
            dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrabHovered, get_color('hover'))
            dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrabActive, get_color('active'))
            
            # Modal window dim background
            dpg.add_theme_color(dpg.mvThemeCol_ModalWindowDimBg, (0, 0, 0, 128))
    
    dpg.bind_theme(global_theme)


# Font file candidates in preference order
_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Helvetica.ttc",  # macOS fallback
    "C:/Windows/Fonts/arial.ttf",           # Windows fallback
]

_font_registry = {}  # tag -> size mapping for reuse


def _find_font_file():
    """Find the first available system font file."""
    import os
    for path in _FONT_CANDIDATES:
        if os.path.exists(path):
            return path
    return None


def _register_fonts(dpg):
    """Register fonts at design-system sizes and bind as global.
    
    Sizes are in pixels (pt * 96/72 ≈ pt * 1.33).
    Design system: body=14pt→19px, h2=16pt→21px, h1=20pt→27px, display=24pt→32px
    """
    import os
    font_path = _find_font_file()
    if not font_path:
        # No system font found; DPG will use its built-in default
        return
    
    # Register each size variant (DPG requires separate registrations per size)
    sizes = {
        'display': 32,   # 24pt
        'h1': 27,        # 20pt  
        'h2': 21,        # 16pt
        'body': 19,      # 14pt (minimum readable)
        'caption': 16,   # 12pt
        'small': 13,     # 10pt
    }
    
    for name, size in sizes.items():
        tag = f"font_{name}_{size}"
        if not dpg.does_item_exist(tag):
            try:
                dpg.add_font(font_path, size, tag=tag)
                _font_registry[name] = tag
            except Exception:
                pass  # Font registration failed; fall back to default
    
    # Bind body font as global default so ALL text uses it
    if 'body' in _font_registry:
        dpg.add_font_global_fonts(_font_registry['body'])


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

"""
Example usage in Dear PyGui code:

from gui_dpg.theme import COLORS, FONTS, SPACING, apply_dark_theme
import dearpygui.dearpygui as dpg

# Apply theme at startup
dpg.create_context()
apply_dark_theme()

# Use colors
with dpg.window(label="Example"):
    # Primary text
    dpg.add_text("Main heading", color=get_color('text_primary'))
    
    # Secondary text  
    dpg.add_text("Subtitle", color=get_color('text_secondary'))
    
    # Success message
    dpg.add_text("Operation completed!", color=get_color('accent_success'))
    
    # Error message
    dpg.add_text("Something went wrong", color=get_color('accent_error'))

# Use spacing values
padding = SPACING['md']  # 16px
dpg.add_same_line(offset=padding)

# Typography reference (for manual sizing)
body_size = FONTS['body'][1]  # 14pt
"""