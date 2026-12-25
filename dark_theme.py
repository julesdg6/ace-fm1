#!/usr/bin/env python3
"""Dark theme configuration for ace-fm1 GUI."""

# Dark color palette - softer contrast
DARK_THEME = {
    'bg': '#1e1e1e',
    'bg_secondary': '#252526',
    'bg_tertiary': '#2d2d30',
    'fg': '#b0b0b0',  # Softer grey instead of bright white
    'fg_secondary': '#707070',
    'accent': '#007acc',
    'accent_hover': '#0e639c',
    'border': '#3e3e42',
    'select': '#264f78',
    'error': '#f14c4c',
    'warning': '#cca700',
    'success': '#4ec9b0',
}

# Tkinter style configuration
def configure_dark_theme(root):
    """Apply dark theme to tkinter root window."""
    from tkinter import ttk
    
    style = ttk.Style(root)
    style.theme_use('clam')
    
    # Configure colors
    bg = DARK_THEME['bg']
    bg_secondary = DARK_THEME['bg_secondary']
    fg = DARK_THEME['fg']
    accent = DARK_THEME['accent']
    border = DARK_THEME['border']
    
    root.configure(bg=bg)
    
    # Frames
    style.configure('TFrame', background=bg)
    style.configure('TLabelframe', background=bg, foreground=fg, borderwidth=1, relief=tk.FLAT)
    style.configure('TLabelframe.Label', background=bg, foreground=fg)
    
    # PanedWindow (the dividers between panels)
    style.configure('TPanedwindow', background=bg, borderwidth=0)
    style.configure('Sash', background=border, sashthickness=3)
    
    # Labels - much larger fonts for readability (minimum 14pt)
    style.configure('TLabel', background=bg, foreground=fg, font=('TkDefaultFont', 14))
    style.configure('Title.TLabel', background=bg, foreground=fg, font=('TkDefaultFont', 20, 'bold'))
    style.configure('Header.TLabel', background=bg, foreground=fg, font=('TkDefaultFont', 18, 'bold'))
    
    # Buttons - larger with generous padding so text is never hidden
    style.configure('TButton', 
                   background=bg_secondary, 
                   foreground=fg,
                   borderwidth=1,
                   focuscolor=accent,
                   padding=[20, 10],
                   font=('TkDefaultFont', 14))
    style.map('TButton',
             background=[('active', accent)],
             foreground=[('active', '#e0e0e0')])
    
    # Entry fields - larger with padding
    style.configure('TEntry',
                   fieldbackground=bg_secondary,
                   foreground=fg,
                   insertcolor=fg,
                   borderwidth=1,
                   padding=[12, 8],
                   font=('TkDefaultFont', 14))
    
    # Spinboxes - larger
    style.configure('TSpinbox',
                   fieldbackground=bg_secondary,
                   foreground=fg,
                   insertcolor=fg,
                   arrowcolor=fg,
                   borderwidth=1,
                   padding=[12, 8],
                   font=('TkDefaultFont', 14))
    
    # Comboboxes - larger
    style.configure('TCombobox',
                   fieldbackground=bg_secondary,
                   foreground=fg,
                   background=bg_secondary,
                   arrowcolor=fg,
                   borderwidth=1,
                   padding=[12, 8],
                   font=('TkDefaultFont', 14))
    
    # Checkbuttons - larger
    style.configure('TCheckbutton',
                   background=bg,
                   foreground=fg,
                   font=('TkDefaultFont', 14))
    style.map('TCheckbutton',
             background=[('active', bg)])
    
    # Radiobuttons - larger
    style.configure('TRadiobutton',
                   background=bg,
                   foreground=fg,
                   font=('TkDefaultFont', 14))
    style.map('TRadiobutton',
             background=[('active', bg)])
    
    # Notebook (tabs) - much larger with more padding for readability
    style.configure('TNotebook',
                   background=bg,
                   borderwidth=0,
                   tabmargins=[2, 5, 0, 0])
    style.configure('TNotebook.Tab',
                   background=bg_secondary,
                   foreground=fg,
                   padding=[24, 12],
                   borderwidth=1,
                   font=('TkDefaultFont', 14))
    style.map('TNotebook.Tab',
             background=[('selected', bg)],
             foreground=[('selected', fg)])
    
    # Listbox - style for ttk version
    style.configure('TListbox',
                   background=bg_secondary,
                   foreground=fg,
                   selectbackground=accent,
                   selectforeground='#e0e0e0')
    
    # Scrollbars
    style.configure('TScrollbar',
                   background=bg_secondary,
                   troughcolor=bg,
                   borderwidth=0)
    
    # Separators
    style.configure('TSeparator',
                   background=border)
    
    # Progressbar
    style.configure('TProgressbar',
                   background=accent,
                   troughcolor=bg_secondary,
                   borderwidth=0)
    
    return style


def create_dark_text_widget(parent, **kwargs):
    """Create a dark-themed Text widget."""
    from tkinter import Text, Scrollbar
    
    text = Text(parent,
               bg=DARK_THEME['bg_secondary'],
               fg=DARK_THEME['fg'],
               insertbackground=DARK_THEME['fg'],
               selectbackground=DARK_THEME['select'],
               selectforeground='white',
               relief=tk.FLAT,
               borderwidth=1,
               **kwargs)
    
    return text


def create_dark_listbox(parent, **kwargs):
    """Create a dark-themed Listbox widget."""
    from tkinter import Listbox
    
    listbox = Listbox(parent,
                     bg=DARK_THEME['bg_secondary'],
                     fg=DARK_THEME['fg'],
                     selectbackground=DARK_THEME['accent'],
                     selectforeground='white',
                     relief=tk.FLAT,
                     borderwidth=1,
                     **kwargs)
    
    return listbox


# Import tkinter for widget creation functions
import tkinter as tk