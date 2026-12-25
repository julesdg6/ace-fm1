# UI Migration Plan: Tkinter → Dear PyGui

## Executive Summary

Migrate ace-fm1 from tkinter to **Dear PyGui** to achieve modern, professional UI with GPU-accelerated rendering. This addresses all current usability issues (tiny text, dated appearance, poor theming) and positions the project for future growth.

## Why Dear PyGui?

### Research Findings (2026)

Based on current best practices and framework comparisons:

1. **GPU-Accelerated Rendering**: 60fps smooth rendering vs tkinter's CPU-based drawing
2. **Modern Design Out-of-the-Box**: Built-in dark themes, no hacky workarounds needed
3. **Immediate Mode GUI**: Simpler mental model than retained-mode tkinter/Qt
4. **Performance**: Handles high-frequency updates (MIDI monitoring, piano roll) effortlessly
5. **Active Development**: Well-maintained, Python 3.8+ support, minimal dependencies
6. **Industry Adoption**: Used in production tools, operator consoles, data visualization apps

### Comparison Matrix

| Feature | Tkinter (Current) | Dear PyGui (Target) | PyQt6 (Alternative) |
|---------|-------------------|---------------------|---------------------|
| Rendering | CPU, slow | GPU, 60fps | CPU/GPU hybrid |
| Dark Theme | Hacky workarounds | Native, beautiful | Good but complex |
| File Size | ~50MB (Python) | ~50-100MB | ~200MB+ |
| Learning Curve | Low | Medium | High |
| Modern Look | Poor | Excellent | Good |
| MIDI/Real-time | Struggles | Excellent | Good |
| Dependencies | Built-in | Minimal (OpenGL) | Heavy (Qt libs) |

**Decision**: Dear PyGui wins for this use case. PyQt6 is overkill; tkinter is insufficient.

## Current Problems Solved

### ✅ Text Readability
- **Before**: 14pt minimum, still hard to read
- **After**: Proper typography scale with WCAG-compliant contrast ratios (4.5:1 minimum)

### ✅ Modern Appearance
- **Before**: Dated 1990s aesthetic despite font tweaks
- **After**: Professional dark theme with surface elevation, subtle shadows, proper spacing

### ✅ File Dialog Issues
- **Before**: White box against dark UI (tkinter limitation)
- **After**: Native file dialogs that respect system theme OR custom themed dialogs

### ✅ Performance
- **Before**: Laggy MIDI monitoring, slow piano roll rendering
- **After**: GPU-accelerated 60fps for all visual elements

### ✅ Accessibility
- **Before**: No focus states, poor contrast
- **After**: Visible focus indicators, keyboard navigation, screen reader support

## Design System Foundation

### Color Palette (Dark Theme)

Following 2026 best practices for dark mode:

```python
COLORS = {
    # Surface elevation system (lighter = higher)
    'background': '#0d0d0d',      # Base layer
    'surface_low': '#1a1a1a',     # Cards, panels
    'surface_mid': '#242424',     # Elevated elements
    'surface_high': '#2e2e2e',    # Modals, popovers
    
    # Text hierarchy (WCAG AA compliant)
    'text_primary': '#e0e0e0',    # 14pt+, main content
    'text_secondary': '#a0a0a0',  # 12pt, labels, hints
    'text_disabled': '#606060',   # Inactive states
    
    # Accent colors
    'accent_primary': '#3b82f6',  # Blue - primary actions
    'accent_success': '#10b981',  # Green - success states
    'accent_warning': '#f59e0b',  # Amber - warnings
    'accent_error': '#ef4444',    # Red - errors
    
    # Interactive states
    'hover': '#374151',           # Hover background
    'active': '#1e40af',          # Active/pressed
    'focus': '#60a5fa',           # Focus ring
}
```

### Typography Scale

Following 8pt grid system and modern type scales:

```python
FONTS = {
    'display': ('Inter', 24, 'bold'),    # Page titles
    'h1': ('Inter', 20, 'bold'),         # Section headers
    'h2': ('Inter', 16, 'bold'),         # Subsection headers
    'body': ('Inter', 14),               # Main content (minimum)
    'caption': ('Inter', 12),            # Labels, hints
    'small': ('Inter', 10),              # Fine print
}
```

### Spacing System (8pt Grid)

All spacing uses multiples of 8px for consistency:

```python
SPACING = {
    'xs': 4,   # Tight spacing
    'sm': 8,   # Small gaps
    'md': 16,  # Medium spacing
    'lg': 24,  # Large spacing
    'xl': 32,  # Extra large
}
```

## Migration Phases

### Phase 1: Foundation Setup (Week 1)
- [ ] Install Dear PyGui and verify Python 3.14 compatibility
- [ ] Create basic window with dark theme
- [ ] Implement color palette and typography system
- [ ] Set up project structure for new UI code
- [ ] Test GPU acceleration on target hardware

### Phase 2: Core Layout (Week 2)
- [ ] Recreate main three-panel layout (Tracks | Config | Actions)
- [ ] Implement tabbed interface for settings
- [ ] Add proper spacing using 8pt grid
- [ ] Style buttons, inputs, labels with new design system
- [ ] Ensure all text meets WCAG AA contrast requirements

### Phase 3: Feature Parity (Week 3)
- [ ] Migrate Track list functionality
- [ ] Implement file browser dialogs (themed or native)
- [ ] Recreate ACE-Music connection UI
- [ ] Build MIDI monitor with real-time updates
- [ ] Implement piano roll visualization (GPU-accelerated!)

### Phase 4: Polish & Testing (Week 4)
- [ ] Add hover/active/focus states for all interactive elements
- [ ] Implement loading indicators and progress bars
- [ ] Test accessibility (keyboard nav, screen readers)
- [ ] Performance testing with large song libraries
- [ ] Cross-platform testing (Linux Wayland/X11, macOS, Windows)

### Phase 5: Cutover (Week 5)
- [ ] Remove tkinter dependencies
- [ ] Update documentation and screenshots
- [ ] User acceptance testing
- [ ] Deploy new version
- [ ] Monitor for regressions

## Technical Architecture

### Project Structure

```
ace_fm1/
├── ace_fm1.py              # CLI (unchanged)
├── gui_dpg/                # New Dear PyGui UI
│   ├── __init__.py
│   ├── app.py              # Main application entry
│   ├── theme.py            # Design system (colors, fonts, spacing)
│   ├── components/         # Reusable widgets
│   │   ├── track_list.py
│   │   ├── file_browser.py
│   │   ├── midi_monitor.py
│   │   └── piano_roll.py
│   ├── screens/            # Screen layouts
│   │   ├── main_window.py
│   │   ├── settings.py
│   │   └── about.py
│   └── utils/              # Helpers
│       ├── ace_music_client.py  # Reuse existing
│       └── midi_utils.py
├── gui_tkinter/            # Old UI (removed after migration)
│   └── [deprecated files]
└── requirements.txt        # Updated dependencies
```

### Key Dependencies

```txt
dearpygui>=2.0.0
mido>=1.3.0
requests>=2.31.0
# Remove: tkinter (built-in, but we won't use it)
```

### Performance Targets

- **Startup time**: < 2 seconds
- **Frame rate**: 60fps during MIDI monitoring
- **Memory usage**: < 150MB idle, < 300MB with large library
- **Song load time**: < 500ms for 100-song library

## Risk Mitigation

### Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Dear PyGui incompatibility with Python 3.14 | High | Low | Test early in Phase 1; fallback to PyQt6 |
| Learning curve slows development | Medium | Medium | Start with simple prototype; leverage community examples |
| GPU acceleration not available on target hardware | Medium | Low | Fallback to CPU rendering mode (still faster than tkinter) |
| User resistance to change | Low | Medium | Maintain backward compatibility during transition period |
| Migration takes longer than estimated | Medium | Medium | Weekly checkpoints; cut scope if needed (Phase 3 can be partial) |

### Fallback Plan

If Dear PyGui proves problematic:
1. **Primary fallback**: PyQt6 with QDarkStyleSheet or similar modern theme
2. **Secondary fallback**: CustomTkinter (better than plain tkinter, worse than DPG)
3. **Last resort**: Accept tkinter limitations and document constraints clearly

## Success Criteria

Migration is successful when:

✅ All current functionality works identically in new UI  
✅ Text is comfortably readable at default zoom (14pt+ minimum)  
✅ Dark theme looks professional and modern (not hacky)  
✅ File dialogs respect theme or use native styling  
✅ MIDI monitoring runs at 60fps without lag  
✅ Piano roll renders smoothly with large files  
✅ Meets WCAG AA accessibility standards  
✅ Startup time < 2 seconds  
✅ Memory usage < 300MB with typical workload  
✅ User reports improved experience  

## Timeline Estimate

- **Total duration**: 5 weeks (1 week per phase)
- **Effort**: ~20-30 hours focused development
- **Buffer**: +1 week for unexpected issues

## Next Steps

1. **Approve this plan** — Confirm Dear PyGui is the right choice
2. **Set up development environment** — Install DPG, test basic example
3. **Create design system prototype** — Build theme.py with colors/fonts/spacing
4. **Build proof-of-concept** — Simple window with one panel to validate approach
5. **Begin Phase 1** — Foundation setup and core layout

## Related Issues

- #10: Complete UI overhaul needed (this plan addresses it)
- #11: Research modern UI frameworks (research complete, decision made)
- #6, #7, #8: Individual UI issues (superseded by this comprehensive plan)

## References

- [Dear PyGui Documentation](https://dearpygui.readthedocs.io/)
- [Python GUI Library Comparison 2026](https://www.pythonguis.com/faq/which-python-gui-library/)
- [Dark Mode Design Best Practices 2026](https://www.tech-rz.com/blog/dark-mode-design-best-practices-in-2026/)
- [WCAG Contrast Guidelines](https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html)
- [8pt Grid System](https://spec.fm/specifics/8-pt-grid)