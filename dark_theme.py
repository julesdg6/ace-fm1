#!/usr/bin/env python3
"""Dark theme configuration for ace-fm1 GUI."""

# Dark color palette
DARK_THEME = {
    'bg': '#1e1e1e',
    'bg_secondary': '#252526',
    'bg_tertiary': '#2d2d30',
    'fg': '#d4d4d4',
    'fg_secondary': '#858585',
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
    style.configure('TLabelframe', background=bg, foreground=fg)
    style.configure('TLabelframe.Label', background=bg, foreground=fg)
    
    # Labels
    style.configure('TLabel', background=bg, foreground=fg)
    style.configure('Title.TLabel', background=bg, foreground=fg, font=('TkDefaultFont', 12, 'bold'))
    
    # Buttons
    style.configure('TButton', 
                   background=bg_secondary, 
                   foreground=fg,
                   borderwidth=1,
                   focuscolor=accent)
    style.map('TButton',
             background=[('active', accent)],
             foreground=[('active', 'white')])
    
    # Entry fields
    style.configure('TEntry',
                   fieldbackground=bg_secondary,
                   foreground=fg,
                   insertcolor=fg,
                   borderwidth=1)
    
    # Spinboxes
    style.configure('TSpinbox',
                   fieldbackground=bg_secondary,
                   foreground=fg,
                   insertcolor=fg,
                   arrowcolor=fg,
                   borderwidth=1)
    
    # Comboboxes
    style.configure('TCombobox',
                   fieldbackground=bg_secondary,
                   foreground=fg,
                   background=bg_secondary,
                   arrowcolor=fg,
                   borderwidth=1)
    
    # Checkbuttons
    style.configure('TCheckbutton',
                   background=bg,
                   foreground=fg)
    style.map('TCheckbutton',
             background=[('active', bg)])
    
    # Radiobuttons
    style.configure('TRadiobutton',
                   background=bg,
                   foreground=fg)
    style.map('TRadiobutton',
             background=[('active', bg)])
    
    # Notebook (tabs)
    style.configure('TNotebook',
                   background=bg,
                   borderwidth=0)
    style.configure('TNotebook.Tab',
                   background=bg_secondary,
                   foreground=fg,
                   padding=[10, 5],
                   borderwidth=1)
    style.map('TNotebook.Tab',
             background=[('selected', bg)],
             foreground=[('selected', fg)])
    
    # Listbox
    style.configure('TListbox',
                   background=bg_secondary,
                   foreground=fg,
                   selectbackground=accent,
                   selectforeground='white')
    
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