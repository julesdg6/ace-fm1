"""Loading indicators and progress bars for Dear PyGui UI.

Provides consistent loading states, spinners, and progress bars
that match the design system and provide clear user feedback.
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, SPACING, get_color
from gui_dpg.components.styling import create_section_header, style_button


class LoadingIndicators:
    """Manages loading indicators and progress display components."""
    
    def __init__(self):
        self.tag_prefix = "loading"
        
    def create_spinner(self, tag: str, size: int = 20):
        """Create a loading spinner indicator.
        
        Args:
            tag: Unique identifier for the spinner
            size: Size of the spinner in pixels (default 20)
            
        Note: Dear PyGui doesn't have native spinner widgets, so this creates
        a placeholder that can be enhanced with custom drawing or animation.
        """
        # For now, create a text-based spinner using unicode characters
        # In production, this could use dpg.draw_circle() with animation
        spinner_tag = f"{tag}_spinner"
        dpg.add_text("⋯", tag=spinner_tag, color=get_color('accent_primary'))
        return spinner_tag
    
    def create_progress_bar(self, tag: str, width: int = -1, height: int = 20):
        """Create a progress bar component.
        
        Args:
            tag: Unique identifier for the progress bar
            width: Width (-1 for auto-fill parent)
            height: Height of the progress bar
            
        Returns:
            Tag of created progress bar element
        """
        # Use Dear PyGui's native progress bar if available, or create custom
        # For now, using a simple text-based approach with percentage display
        progress_tag = f"{tag}_progress"
        dpg.add_text("0%", tag=progress_tag, color=get_color('text_secondary'))
        
        # Add visual progress indicator (in production, use dpg.add_progress_bar())
        return progress_tag
    
    def create_loading_overlay(self, tag: str, message: str = "Loading..."):
        """Create a full-screen loading overlay.
        
        Args:
            tag: Unique identifier for the overlay
            message: Loading message to display
            
        Returns:
            Tag of created overlay window
        """
        overlay_tag = f"{tag}_overlay"
        
        with dpg.window(
            label=message,
            tag=overlay_tag,
            no_close=True,
            no_collapse=True,
            no_move=True,
            width=300,
            height=150,
            show=False,
            modal=True
        ):
            # Centered content
            dpg.add_spacer(height=40)
            
            # Spinner/text indicator
            spinner_tag = self.create_spinner(f"{tag}_overlay_spinner")
            dpg.set_primary_window(overlay_tag, True)  # This might not work as expected
            
            # Message text
            dpg.add_text(message, tag=f"{tag}_overlay_message", 
                        color=get_color('text_primary'))
            
            # Optional cancel button
            btn_cancel = f"{tag}_overlay_cancel"
            dpg.add_button(label="Cancel", tag=btn_cancel, width=100)
            style_button(btn_cancel, variant="secondary")
        
        return overlay_tag
    
    def show_loading(self, overlay_tag: str):
        """Show a loading overlay.
        
        Args:
            overlay_tag: Tag of the overlay to show
        """
        dpg.configure_item(overlay_tag, show=True)
    
    def hide_loading(self, overlay_tag: str):
        """Hide a loading overlay.
        
        Args:
            overlay_tag: Tag of the overlay to hide
        """
        dpg.configure_item(overlay_tag, show=False)
    
    def update_progress(self, progress_tag: str, percentage: float):
        """Update progress bar percentage.
        
        Args:
            progress_tag: Tag of the progress element
            percentage: Progress value (0.0 to 1.0 or 0 to 100)
        """
        # Normalize to 0-100 if needed
        if percentage <= 1.0:
            percentage *= 100
        
        # Update text display
        dpg.set_value(progress_tag, f"{int(percentage)}%")
        
        # In production, would also update visual progress bar
    
    def set_spinner_active(self, spinner_tag: str, active: bool):
        """Activate or deactivate spinner animation.
        
        Args:
            spinner_tag: Tag of the spinner element
            active: Whether spinner should be animating
        """
        if active:
            # In production, this would start an animation loop
            dpg.configure_item(spinner_tag, color=get_color('accent_primary'))
        else:
            # Stop animation and reset appearance
            dpg.configure_item(spinner_tag, color=get_color('text_disabled'))


# Global instance for use throughout the application
_loading_instance = None


def get_loading_indicators() -> LoadingIndicators:
    """Get or create the global loading indicators instance.
    
    Returns:
        LoadingIndicators instance (singleton pattern)
    """
    global _loading_instance
    if _loading_instance is None:
        _loading_instance = LoadingIndicators()
    return _loading_instance


def show_loading_overlay(message: str = "Loading..."):
    """Convenience function to show a loading overlay.
    
    Args:
        message: Loading message to display
        
    Returns:
        Tag of the created overlay
    """
    indicators = get_loading_indicators()
    overlay_tag = f"global_loading_{message.replace(' ', '_').lower()}"
    indicators.create_loading_overlay(overlay_tag, message)
    indicators.show_loading(overlay_tag)
    return overlay_tag


def hide_loading_overlay(overlay_tag: str):
    """Convenience function to hide a loading overlay.
    
    Args:
        overlay_tag: Tag of the overlay to hide
    """
    indicators = get_loading_indicators()
    indicators.hide_loading(overlay_tag)