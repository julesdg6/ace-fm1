"""File browser dialog component for Dear PyGui UI.

Provides themed file selection dialogs that respect the dark theme,
replacing tkinter's native file dialogs which don't support theming well.
"""
import dearpygui.dearpygui as dpg
from gui_dpg.theme import COLORS, SPACING, get_color
from gui_dpg.components.styling import create_section_header, style_button


class FileBrowserDialog:
    """Manages themed file browser dialogs."""
    
    def __init__(self):
        self.dialog_tag = "file_browser_dialog"
        self.current_path = "."
        self.file_filter = "*"
        self.callback = None
        
    def create_widget(self):
        """Create the file browser dialog (initially hidden)."""
        
        # Create modal-style window for file browsing
        with dpg.window(
            label="Select File",
            tag=self.dialog_tag,
            no_close=True,
            no_collapse=True,
            no_move=True,
            width=600,
            height=500,
            show=False,
            modal=True
        ):
            # Current path display
            create_section_header("Current Location", level=2)
            dpg.add_text(tag=f"{self.dialog_tag}_path_display", 
                        color=get_color('text_secondary'))
            
            dpg.add_spacer(height=SPACING['md'])
            
            # File list container
            with dpg.child_window(tag=f"{self.dialog_tag}_file_list", height=-121):
                dpg.add_text("No files found", 
                           tag=f"{self.dialog_tag}_empty_message",
                           color=get_color('text_disabled'))
            
            dpg.add_separator()
            
            # Filter controls and action buttons
            with dpg.group(horizontal=True):
                dpg.add_input_text(tag=f"{self.dialog_tag}_filter_input",
                                 default_value="*",
                                 width=-201,
                                 hint="Filter files (e.g., *.abc, *.mid)...")
                
                btn_apply = f"{self.dialog_tag}_btn_apply_filter"
                dpg.add_button(label="Apply Filter", tag=btn_apply, width=100,
                             callback=self._on_apply_filter)
                style_button(btn_apply, variant="secondary")
            
            dpg.add_spacer(height=SPACING['sm'])
            
            # Action buttons at bottom
            with dpg.group(horizontal=True):
                btn_cancel = f"{self.dialog_tag}_btn_cancel"
                dpg.add_button(label="Cancel", tag=btn_cancel, width=100,
                             callback=self._on_cancel)
                style_button(btn_cancel, variant="secondary")
                
                btn_open = f"{self.dialog_tag}_btn_open"
                dpg.add_button(label="Open", tag=btn_open, width=100,
                             callback=self._on_open)
                style_button(btn_open, variant="primary")
    
    def show(self, file_filter: str = "*", callback=None):
        """Show the file browser dialog.
        
        Args:
            file_filter: File pattern to filter (e.g., '*.abc', '*.mid')
            callback: Function to call when file is selected: callback(file_path)
        """
        self.file_filter = file_filter
        self.callback = callback
        
        # Update filter input
        dpg.set_value(f"{self.dialog_tag}_filter_input", file_filter)
        
        # Load current directory contents
        self._load_directory(self.current_path)
        
        # Show dialog
        dpg.configure_item(self.dialog_tag, show=True)
    
    def hide(self):
        """Hide the file browser dialog."""
        dpg.configure_item(self.dialog_tag, show=False)
    
    def _on_apply_filter(self):
        """Handle Apply Filter button click."""
        filter_text = dpg.get_value(f"{self.dialog_tag}_filter_input")
        self.file_filter = filter_text
        self._load_directory(self.current_path)
    
    def _on_cancel(self):
        """Handle Cancel button click."""
        self.hide()
    
    def _on_open(self):
        """Handle Open button click - select first file in list."""
        # In a full implementation, this would get the selected item from the list
        # For now, we'll use a placeholder approach
        if hasattr(self, '_selected_file') and self._selected_file:
            if self.callback:
                self.callback(self._selected_file)
        self.hide()
    
    def _load_directory(self, path: str):
        """Load directory contents into the file list.
        
        Args:
            path: Directory path to load
        """
        import os
        
        try:
            # Update path display
            dpg.set_value(f"{self.dialog_tag}_path_display", path)
            
            # Get directory contents
            entries = os.listdir(path)
            
            # Filter based on file_filter pattern
            if self.file_filter and self.file_filter != "*":
                import fnmatch
                entries = [e for e in entries if fnmatch.fnmatch(e, self.file_filter)]
            
            # Sort: directories first, then files
            dirs = sorted([e for e in entries if os.path.isdir(os.path.join(path, e))])
            files = sorted([e for e in entries if os.path.isfile(os.path.join(path, e))])
            entries = dirs + files
            
            # Clear existing items and populate list
            # Note: In production, this would use dynamic item creation/deletion
            # For now, we'll rely on the initial structure
            
            empty_tag = f"{self.dialog_tag}_empty_message"
            if dpg.does_item_exist(empty_tag):
                if entries:
                    dpg.configure_item(empty_tag, show=False)
                else:
                    dpg.configure_item(empty_tag, show=True)
            
            # Store for potential selection (simplified approach)
            self._current_entries = entries
            
        except Exception as e:
            print(f"Error loading directory {path}: {e}")
            dpg.set_value(f"{self.dialog_tag}_path_display", f"Error: {str(e)}")


# Global instance for use throughout the application
_file_browser_instance = None


def get_file_browser() -> FileBrowserDialog:
    """Get or create the global file browser instance.
    
    Returns:
        FileBrowserDialog instance (singleton pattern)
    """
    global _file_browser_instance
    if _file_browser_instance is None:
        _file_browser_instance = FileBrowserDialog()
    return _file_browser_instance


def browse_for_file(file_filter: str = "*", callback=None):
    """Convenience function to show file browser dialog.
    
    Args:
        file_filter: File pattern to filter (e.g., '*.abc', '*.mid')
        callback: Function to call when file is selected: callback(file_path)
    """
    browser = get_file_browser()
    browser.show(file_filter=file_filter, callback=callback)