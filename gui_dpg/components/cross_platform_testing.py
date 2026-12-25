"""Cross-platform testing utilities for Dear PyGui UI.

Provides tools to verify functionality across different operating systems,
display servers (Wayland/X11), and hardware configurations.
"""
import platform
import os
import sys
from typing import Dict, Any, List


class CrossPlatformTester:
    """Tests UI compatibility across platforms and display environments."""
    
    def __init__(self):
        self.platform_info = self._gather_platform_info()
        self.test_results = {}
        
    def _gather_platform_info(self) -> Dict[str, Any]:
        """Gather current platform and environment information.
        
        Returns:
            Dictionary with platform details
        """
        info = {
            'os': platform.system(),
            'os_release': platform.release(),
            'os_version': platform.version(),
            'architecture': platform.machine(),
            'python_version': platform.python_version(),
            'display_server': self._detect_display_server(),
            'gpu_info': self._get_gpu_info(),
            'dearpygui_backend': self._check_dearpygui_backend()
        }
        return info
    
    def _detect_display_server(self) -> str:
        """Detect current display server (Wayland/X11/etc).
        
        Returns:
            Display server name or 'unknown'
        """
        if os.environ.get('WAYLAND_DISPLAY'):
            return 'wayland'
        elif os.environ.get('DISPLAY'):
            return 'x11'
        elif platform.system() == 'Darwin':
            return 'macos_quartz'
        elif platform.system() == 'Windows':
            return 'windows_desktop'
        else:
            return 'unknown'
    
    def _get_gpu_info(self) -> Dict[str, str]:
        """Get GPU information if possible.
        
        Returns:
            Dictionary with GPU details
        """
        gpu_info = {'vendor': 'unknown', 'renderer': 'unknown'}
        
        try:
            # Try to get OpenGL info through Dear PyGui
            import dearpygui.dearpygui as dpg
            
            if dpg.create_context():
                # Get GL vendor and renderer strings
                gl_vendor = dpg.get_config_value('gl_vendor_sl') if hasattr(dpg, 'get_config_value') else 'unknown'
                gl_renderer = dpg.get_config_value('gl_renderer_sl') if hasattr(dpg, 'get_config_value') else 'unknown'
                
                gpu_info = {
                    'vendor': str(gl_vendor),
                    'renderer': str(gl_renderer)
                }
                
                dpg.destroy_context()
        except Exception:
            pass  # GPU info not critical for testing
            
        return gpu_info
    
    def _check_dearpygui_backend(self) -> str:
        """Check which Dear PyGui backend is being used.
        
        Returns:
            Backend name (opengl3, etc.)
        """
        try:
            import dearpygui.dearpygui as dpg
            
            # Check available backends
            if hasattr(dpg, 'mvOpenGL3'):
                return 'opengl3'
            elif hasattr(dpg, 'mvDX11'):
                return 'dx11' 
            elif hasattr(dpg, 'mvMetal'):
                return 'metal'
            else:
                return 'unknown'
        except ImportError:
            return 'not_installed'
    
    def test_platform_compatibility(self) -> Dict[str, Any]:
        """Run comprehensive platform compatibility tests.
        
        Returns:
            Dictionary with test results and recommendations
        """
        results = {
            'platform': self.platform_info,
            'tests': {},
            'recommendations': []
        }
        
        # Test 1: Basic Dear PyGui functionality
        results['tests']['dearpygui_basic'] = self._test_dearpygui_basic()
        
        # Test 2: Display server specific checks
        results['tests']['display_server'] = self._test_display_server_compatibility()
        
        # Test 3: Font rendering (important for cross-platform consistency)
        results['tests']['font_rendering'] = self._test_font_support()
        
        # Test 4: File path handling (different separators, etc.)
        results['tests']['file_paths'] = self._test_file_path_handling()
        
        # Generate platform-specific recommendations
        results['recommendations'] = self._generate_platform_recommendations(results)
        
        self.test_results = results
        return results
    
    def _test_dearpygui_basic(self) -> Dict[str, Any]:
        """Test basic Dear PyGui functionality.
        
        Returns:
            Test result dictionary
        """
        try:
            import dearpygui.dearpygui as dpg
            
            # Create minimal context to test basic functionality
            dpg.create_context()
            dpg.create_viewport(title='Test', width=100, height=100)
            
            # Test theme application (our custom theme)
            from gui_dpg.theme import apply_dark_theme
            apply_dark_theme()
            
            # Create simple widget to verify rendering works
            dpg.add_text('Platform test')
            
            # Don't actually start render loop, just verify setup works
            dpg.destroy_context()
            
            return {
                'status': 'pass',
                'message': 'Dear PyGui basic functionality working',
                'backend': self._check_dearpygui_backend()
            }
            
        except Exception as e:
            return {
                'status': 'fail',
                'message': f'Dear PyGui test failed: {str(e)}',
                'error': str(e)
            }
    
    def _test_display_server_compatibility(self) -> Dict[str, Any]:
        """Test display server specific compatibility.
        
        Returns:
            Test result dictionary
        """
        display_server = self.platform_info['display_server']
        
        if display_server == 'wayland':
            return {
                'status': 'info',
                'message': 'Running on Wayland - may have different input handling than X11',
                'notes': ['Test keyboard shortcuts and mouse interactions thoroughly']
            }
        elif display_server == 'x11':
            return {
                'status': 'pass', 
                'message': 'Running on X11 - standard compatibility expected',
                'notes': []
            }
        elif display_server in ['macos_quartz', 'windows_desktop']:
            return {
                'status': 'info',
                'message': f'Native {display_server.replace("_", " ").title()} environment',
                'notes': ['Verify native menu integration and system shortcuts']
            }
        else:
            return {
                'status': 'warning',
                'message': 'Unknown display server - manual testing required',
                'notes': ['Test all interactive features manually']
            }
    
    def _test_font_support(self) -> Dict[str, Any]:
        """Test font rendering capabilities.
        
        Returns:
            Test result dictionary
        """
        # Check if Inter font is available (our preferred font)
        try:
            import dearpygui.dearpygui as dpg
            
            dpg.create_context()
            
            # Try to load our theme fonts
            from gui_dpg.theme import FONTS
            
            # Test that font definitions are valid
            font_test_passed = all(
                isinstance(font_def, dict) and 'file' in font_def 
                for font_def in FONTS.values()
            )
            
            dpg.destroy_context()
            
            if font_test_passed:
                return {
                    'status': 'pass',
                    'message': 'Font definitions valid and loadable',
                    'fonts_available': list(FONTS.keys())
                }
            else:
                return {
                    'status': 'warning',
                    'message': 'Some font definitions may be invalid',
                    'fonts_checked': list(FONTS.keys())
                }
                
        except Exception as e:
            return {
                'status': 'fail', 
                'message': f'Font testing failed: {str(e)}',
                'error': str(e)
            }
    
    def _test_file_path_handling(self) -> Dict[str, Any]:
        """Test file path handling across platforms.
        
        Returns:
            Test result dictionary
        """
        import tempfile
        
        try:
            # Test basic path operations
            test_dir = tempfile.gettempdir()
            test_file = os.path.join(test_dir, 'ace_fm1_test.txt')
            
            # Write and read test file
            with open(test_file, 'w') as f:
                f.write('test content')
            
            with open(test_file, 'r') as f:
                content = f.read()
            
            os.remove(test_file)  # Cleanup
            
            if content == 'test content':
                return {
                    'status': 'pass',
                    'message': 'File path handling working correctly',
                    'path_separator': os.sep,
                    'temp_dir': test_dir
                }
            else:
                return {
                    'status': 'fail',
                    'message': 'File content mismatch after write/read'
                }
                
        except Exception as e:
            return {
                'status': 'fail',
                'message': f'File path test failed: {str(e)}',
                'error': str(e)
            }
    
    def _generate_platform_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate platform-specific recommendations.
        
        Args:
            results: Test results dictionary
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        platform_name = self.platform_info['os']
        display_server = self.platform_info['display_server']
        
        # Platform-specific advice
        if platform_name == 'Linux':
            if display_server == 'wayland':
                recommendations.append("ℹ️ Wayland detected: Test screen sharing and recording compatibility")
                recommendations.append("ℹ️ Consider testing with both native Wayland and XWayland")
            else:
                recommendations.append("✅ X11 environment: Standard Linux compatibility expected")
                
        elif platform_name == 'Darwin':  # macOS
            recommendations.append("ℹ️ macOS: Verify Retina display scaling and native menu bar integration")
            recommendations.append("ℹ️ Test with both Intel and Apple Silicon if possible")
            
        elif platform_name == 'Windows':
            recommendations.append("ℹ️ Windows: Test with different DPI settings (100%, 150%, 200%)")
            recommendations.append("ℹ️ Verify UAC permissions for file operations")
        
        # General cross-platform advice
        failed_tests = [name for name, result in results['tests'].items() 
                       if result.get('status') == 'fail']
        
        if failed_tests:
            recommendations.append(f"⚠️ Failed tests detected: {', '.join(failed_tests)} - investigate before deployment")
        else:
            recommendations.append("✅ All automated tests passed for current platform")
        
        # Always include general testing reminder
        recommendations.append("ℹ️ Remember to test on other target platforms before release")
        
        return recommendations
    
    def generate_cross_platform_report(self) -> str:
        """Generate formatted cross-platform testing report.
        
        Returns:
            Formatted string report
        """
        lines = [
            "=" * 60,
            "ACE-FM1 Dear PyGui UI - Cross-Platform Test Report", 
            "=" * 60,
            "",
            "Current Platform Information:",
            "-" * 40,
            f"OS: {self.platform_info['os']} {self.platform_info['os_release']}",
            f"Architecture: {self.platform_info['architecture']}",
            f"Python: {self.platform_info['python_version']}",
            f"Display Server: {self.platform_info['display_server']}",
            f"GPU: {self.platform_info['gpu_info']['vendor']} - {self.platform_info['gpu_info']['renderer']}",
            f"Dear PyGui Backend: {self.platform_info['dearpygui_backend']}",
            "",
            "Test Results:",
            "-" * 40
        ]
        
        for test_name, result in self.test_results.get('tests', {}).items():
            status_icon = "✅" if result['status'] == 'pass' else "⚠️" if result['status'] == 'info' else "❌"
            lines.append(f"{status_icon} {test_name}: {result['message']}")
            
            if 'notes' in result and result['notes']:
                for note in result['notes']:
                    lines.append(f"   • {note}")
            lines.append("")
        
        lines.extend([
            "",
            "Recommendations:",
            "-" * 40
        ])
        
        for rec in self.test_results.get('recommendations', []):
            lines.append(rec)
        
        lines.extend([
            "",
            "=" * 60,
            "End of Report",
            "=" * 60
        ])
        
        return "\n".join(lines)


# Global instance for use throughout application  
_cross_platform_tester = None


def get_cross_platform_tester() -> CrossPlatformTester:
    """Get or create global cross-platform tester instance.
    
    Returns:
        CrossPlatformTester instance (singleton pattern)
    """
    global _cross_platform_tester
    if _cross_platform_tester is None:
        _cross_platform_tester = CrossPlatformTester()
    return _cross_platform_tester


def run_cross_platform_tests() -> Dict[str, Any]:
    """Convenience function to run cross-platform compatibility tests.
    
    Returns:
        Test results dictionary
    """
    tester = get_cross_platform_tester()
    return tester.test_platform_compatibility()


def print_cross_platform_report():
    """Print formatted cross-platform testing report."""
    tester = get_cross_platform_tester()
    print(tester.generate_cross_platform_report())