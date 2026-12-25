"""Minimal Dear PyGui test for ace-fm1 migration validation."""
import dearpygui.dearpygui as dpg

# Create context FIRST
dpg.create_context()

# Set up dark theme (built-in)
with dpg.theme() as global_theme:
    with dpg.theme_component(dpg.mvAll):
        dpg.add_theme_color(dpg.mvThemeCol_WindowBg, (13, 13, 13))
        dpg.add_theme_color(dpg.mvThemeCol_Text, (224, 224, 224))
        dpg.add_theme_color(dpg.mvThemeCol_Button, (59, 130, 246))
        dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, (37, 99, 235))
        
dpg.bind_theme(global_theme)

# Create viewport AFTER context
dpg.create_viewport(title="ACE-FM1 DPG Test", width=800, height=600, resizable=True)

# Simple window with dark theme
with dpg.window(label="ACE-FM1 Test", tag="main_window"):
    dpg.add_text("Dear PyGui Migration Test", color=(224, 224, 224))
    dpg.add_separator()
    dpg.add_button(label="Test Button", callback=lambda: print("Button clicked!"))
    dpg.add_input_text(label="Test Input", default_value="Hello")
    
dpg.set_primary_window("main_window", True)

print("✓ Dear PyGui context created successfully")
print("✓ Dark theme applied")
print("✓ Window and widgets initialized")
print("\nStarting render loop... (close window to exit)")

# Start rendering
dpg.setup_dearpygui()
dpg.show_viewport()
dpg.start_dearpygui()
dpg.destroy_context()