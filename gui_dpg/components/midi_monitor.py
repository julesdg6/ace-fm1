"""MIDI monitor component for Dear PyGui UI.

Provides real-time MIDI activity logging with GPU-accelerated rendering
for smooth scrolling during high-frequency updates.
"""
import dearpygui.dearpygui as dpg
from datetime import datetime
from gui_dpg.theme import COLORS, SPACING, get_color
from gui_dpg.components.styling import create_section_header, style_button, create_status_indicator, create_label


class MidiMonitor:
    """Manages real-time MIDI activity monitoring and display."""
    
    def __init__(self):
        self.monitoring_active = False
        self.log_entries = []  # List of log entry dictionaries
        self.max_entries = 1000  # Limit log size to prevent memory issues
        self.tag_prefix = "midi_monitor"
        
    def create_widget(self):
        """Create the MIDI monitor widget."""
        
        # Section header
        create_section_header("MIDI Activity Monitor", level=1)
        
        # Control buttons row
        with dpg.group(horizontal=True):
            btn_clear = f"{self.tag_prefix}_btn_clear"
            dpg.add_button(label="Clear Log", tag=btn_clear, width=100,
                         callback=self._on_clear_log)
            style_button(btn_clear, variant="secondary")
            
            btn_toggle = f"{self.tag_prefix}_btn_toggle"
            self.toggle_button_tag = btn_toggle
            dpg.add_button(label="Pause Monitoring", tag=btn_toggle, width=130,
                         callback=self._on_toggle_monitoring)
            style_button(btn_toggle, variant="warning")
            
            # Status indicator - initially paused since monitoring_active is False
            self.status_tag = f"{self.tag_prefix}_status"
            create_status_indicator("Status: Paused", status_type="info")
        
        dpg.add_spacer(height=SPACING['md'])
        
        # MIDI log display area - scrollable container
        with dpg.child_window(tag=f"{self.tag_prefix}_log_container", height=-61):
            # Empty state message
            dpg.add_text("No MIDI activity yet. Connect a device and start monitoring...",
                        tag=f"{self.tag_prefix}_empty_message",
                        color=get_color('text_disabled'))
            
            # Log entries will be added here dynamically
            # In production, this would use efficient dynamic item management
        
        dpg.add_separator()
        
        # MIDI output device selection
        create_label("MIDI Output Device:", secondary=True)
        dpg.add_combo(items=["Midi Through Port-0", "No devices found"],
                     default_value="Midi Through Port-0",
                     tag=f"{self.tag_prefix}_output_device",
                     width=-1)
    
    def _on_clear_log(self):
        """Handle Clear Log button click."""
        self.log_entries.clear()
        self._update_display()
        print("✓ MIDI log cleared")
    
    def _on_toggle_monitoring(self):
        """Handle Pause/Resume Monitoring button click."""
        self.monitoring_active = not self.monitoring_active
        
        # Update button text and style
        if self.monitoring_active:
            dpg.set_value(self.toggle_button_tag, "Pause Monitoring")
            # Could change button color to warning (yellow) when active
        else:
            dpg.set_value(self.toggle_button_tag, "Resume Monitoring")
            # Could change button color to success (green) when paused
        
        # Update status indicator
        status_text = "Status: Active" if self.monitoring_active else "Status: Paused"
        status_type = "success" if self.monitoring_active else "info"
        
        # In full implementation, update actual status element
        print(f"[MIDI MONITOR] {status_text}")
    
    def add_log_entry(self, message: str, entry_type: str = "info"):
        """Add a new entry to the MIDI log.
        
        Args:
            message: Log message content
            entry_type: Type of entry ('info', 'note_on', 'note_off', 'control_change', etc.)
        """
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]  # Millisecond precision
        
        entry = {
            'timestamp': timestamp,
            'message': message,
            'type': entry_type
        }
        
        self.log_entries.append(entry)
        
        # Trim log if exceeding max size (remove oldest entries)
        if len(self.log_entries) > self.max_entries:
            self.log_entries = self.log_entries[-self.max_entries:]
        
        # Update display (in production, this would be more efficient)
        self._update_display()
    
    def _update_display(self):
        """Update the log display with current entries.
        
        Note: In a production implementation, this would use Dear PyGui's
        dynamic item creation/deletion or virtual scrolling for efficiency.
        This simplified version rebuilds the display each time.
        """
        # Update empty message visibility
        empty_tag = f"{self.tag_prefix}_empty_message"
        if dpg.does_item_exist(empty_tag):
            if self.log_entries:
                dpg.configure_item(empty_tag, show=False)
            else:
                dpg.configure_item(empty_tag, show=True)
        
        # Note: Actual log entry rendering would happen here in production
        # For now, we rely on the structure being set up correctly
    
    def start_monitoring(self):
        """Start MIDI monitoring (called from external MIDI callback)."""
        self.monitoring_active = True
    
    def stop_monitoring(self):
        """Stop MIDI monitoring."""
        self.monitoring_active = False
    
    def get_log_summary(self):
        """Get summary statistics about the current log.
        
        Returns:
            Dictionary with entry counts by type
        """
        summary = {}
        for entry in self.log_entries:
            entry_type = entry['type']
            summary[entry_type] = summary.get(entry_type, 0) + 1
        return summary


# Global instance for use throughout the application
_midi_monitor_instance = None


def get_midi_monitor() -> MidiMonitor:
    """Get or create the global MIDI monitor instance.
    
    Returns:
        MidiMonitor instance (singleton pattern)
    """
    global _midi_monitor_instance
    if _midi_monitor_instance is None:
        _midi_monitor_instance = MidiMonitor()
    return _midi_monitor_instance


def log_midi_message(message: str, entry_type: str = "info"):
    """Convenience function to log a MIDI message.
    
    Args:
        message: Log message content
        entry_type: Type of MIDI message
    """
    monitor = get_midi_monitor()
    if monitor.monitoring_active:
        monitor.add_log_entry(message, entry_type)