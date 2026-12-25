"""Component styling utilities for ACE-FM1 Dear PyGui UI.

Provides consistent styling functions for buttons, inputs, labels,
and other interactive elements following the design system.
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, FONTS, SPACING, get_color


def style_button(tag: str, variant: str = "primary"):
    """Apply consistent styling to a button.
    
    Note: Dear PyGui buttons don't support direct color configuration via configure_item.
    Button colors are controlled by the theme system. This function is a placeholder
    for future theme-based variants or can be extended with custom themes.
    
    Args:
        tag: Button tag to style
        variant: Style variant - 'primary', 'secondary', 'success', 'warning', 'error'
               (Currently all use default theme colors; extend with custom themes later)
    """
    # For now, button styling is handled entirely by the global theme in theme.py
    # Future enhancement: create separate themes for each variant and bind them
    pass


def style_input_text(tag: str, width: int = -1):
    """Apply consistent styling to an input text field.
    
    Args:
        tag: Input text tag to style
        width: Width (-1 for auto-fill parent)
    """
    # Input styling is mostly handled by theme frame colors
    # Add any specific configuration here if needed
    pass


def create_section_header(text: str, level: int = 1):
    """Create a consistently styled section header.
    
    Args:
        text: Header text
        level: Header level (1=h1, 2=h2) - affects font size
        
    Returns:
        Tag of created text element
    """
    if level == 1:
        color = get_color('text_primary')
        # H1 styling would use larger font in full implementation
    else:
        color = get_color('text_secondary')
    
    tag = f"header_{text.replace(' ', '_').lower()}"
    dpg.add_text(text, tag=tag, color=color)
    dpg.add_separator()
    dpg.add_spacer(height=SPACING['md'])
    return tag


def create_label(text: str, secondary: bool = False):
    """Create a consistently styled label.
    
    Args:
        text: Label text
        secondary: If True, use secondary text color (for hints, descriptions)
        
    Returns:
        Tag of created text element
    """
    color = get_color('text_secondary') if secondary else get_color('text_primary')
    tag = f"label_{text.replace(' ', '_').lower()}"
    dpg.add_text(text, tag=tag, color=color)
    return tag


def create_status_indicator(status_text: str, status_type: str = "info"):
    """Create a colored status indicator.
    
    Args:
        status_text: Status message to display
        status_type: Type of status - 'info', 'success', 'warning', 'error'
        
    Returns:
        Tag of created text element
    """
    color_map = {
        'info': get_color('text_secondary'),
        'success': get_color('accent_success'),
        'warning': get_color('accent_warning'),
        'error': get_color('accent_error'),
    }
    
    color = color_map.get(status_type, get_color('text_secondary'))
    tag = f"status_{status_text.replace(' ', '_').lower()}"
    dpg.add_text(status_text, tag=tag, color=color)
    return tag


def apply_component_styles():
    """Apply global component styling rules.
    
    Call this after creating all UI elements to ensure consistent styling.
    This is a placeholder for future global style adjustments.
    """
    # Currently, most styling is done at creation time via theme.py
    # This function can be extended for post-creation adjustments
    pass


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

"""
Example usage in tab content:

from gui_dpg.components.styling import (
    style_button, create_section_header, create_label, 
    create_status_indicator
)

def _create_files_tab():
    # Section header
    create_section_header("File Conversion", level=1)
    
    # Labels
    create_label("ABC Input File:", secondary=True)
    dpg.add_input_text(tag="input_abc_file", width=-101)
    
    # Styled buttons
    with dpg.group(horizontal=True):
        dpg.add_button(label="Browse...", tag="btn_browse")
        style_button("btn_browse", variant="secondary")
        
        dpg.add_button(label="Convert", tag="btn_convert")
        style_button("btn_convert", variant="primary")
    
    # Status indicator
    create_status_indicator("Ready to convert", status_type="info")
"""