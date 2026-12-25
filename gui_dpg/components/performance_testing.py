"""Performance testing utilities for Dear PyGui UI.

Provides tools to measure and optimize performance with large datasets,
particularly song libraries and MIDI operations.
"""
import time
import json
from typing import List, Dict, Any, Callable
from gui_dpg.components.acemusic_connection import get_ace_connection


class PerformanceTester:
    """Measures and reports UI performance metrics."""
    
    def __init__(self):
        self.metrics = {}
        
    def measure_operation(self, operation_name: str, func: Callable, *args, **kwargs):
        """Measure execution time of an operation.
        
        Args:
            operation_name: Human-readable name for the operation
            func: Function to execute and measure
            *args, **kwargs: Arguments to pass to function
            
        Returns:
            Dictionary with timing metrics
        """
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        
        duration_ms = (end_time - start_time) * 1000
        
        metric = {
            'operation': operation_name,
            'duration_ms': round(duration_ms, 2),
            'timestamp': time.time(),
            'success': True
        }
        
        self.metrics[operation_name] = metric
        return result, metric
    
    def test_song_library_loading(self, song_count: int = None):
        """Test performance of loading song libraries of various sizes.
        
        Args:
            song_count: Number of songs to simulate (None = use actual server data)
            
        Returns:
            Dictionary with performance metrics and recommendations
        """
        ace_connection = get_ace_connection()
        
        # Test 1: Actual server load (if connected)
        results = {}
        
        if ace_connection.connected:
            try:
                _, metric = self.measure_operation(
                    "actual_server_load",
                    ace_connection.client.list_songs
                )
                results['server_load'] = metric
                
                actual_count = len(ace_connection.songs)
                results['song_count'] = actual_count
                
            except Exception as e:
                results['server_error'] = str(e)
        
        # Test 2: Simulated large library processing
        if song_count and song_count > 0:
            simulated_songs = [
                {
                    'id': f'sim_{i}',
                    'title': f'Simulated Song {i}',
                    'workspace': 'test_workspace',
                    'status': 'ready'
                }
                for i in range(song_count)
            ]
            
            # Measure list processing performance
            def process_songs(songs):
                processed = []
                for song in songs:
                    # Simulate some processing per song
                    processed.append({
                        'display': f"{song['title']} ({song['status']})",
                        'downloadable': song['status'] == 'ready'
                    })
                return processed
            
            _, metric = self.measure_operation(
                f"process_{song_count}_songs",
                process_songs,
                simulated_songs
            )
            results['simulated_processing'] = metric
        
        # Generate recommendations based on results
        recommendations = self._generate_recommendations(results)
        results['recommendations'] = recommendations
        
        return results
    
    def _generate_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate performance recommendations based on test results.
        
        Args:
            results: Test results dictionary
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Check server load time
        if 'server_load' in results:
            duration = results['server_load']['duration_ms']
            if duration > 2000:  # More than 2 seconds
                recommendations.append(
                    f"⚠️ Server load took {duration:.0f}ms - consider pagination or caching"
                )
            elif duration > 1000:
                recommendations.append(
                    f"ℹ️ Server load took {duration:.0f}ms - acceptable but monitor for growth"
                )
            else:
                recommendations.append(f"✅ Server load performance good ({duration:.0f}ms)")
        
        # Check simulated processing
        sim_keys = [k for k in results.keys() if k.startswith('process_')]
        for key in sim_keys:
            duration = results[key]['duration_ms']
            song_count = int(key.split('_')[1])
            
            if duration > 500:  # More than 500ms for processing
                recommendations.append(
                    f"⚠️ Processing {song_count} songs took {duration:.0f}ms - "
                    f"consider virtual scrolling or lazy loading"
                )
            else:
                recommendations.append(
                    f"✅ Processing {song_count} songs performance good ({duration:.0f}ms)"
                )
        
        # General recommendations
        if not any('⚠️' in r for r in recommendations):
            recommendations.append("✅ Overall performance within acceptable ranges")
        else:
            recommendations.append("ℹ️ Consider implementing virtual scrolling for large libraries (>100 songs)")
        
        return recommendations
    
    def generate_performance_report(self) -> str:
        """Generate formatted performance report.
        
        Returns:
            Formatted string report
        """
        lines = [
            "=" * 60,
            "ACE-FM1 Dear PyGui UI - Performance Test Report",
            "=" * 60,
            "",
            "Test Results:",
            "-" * 40
        ]
        
        for op_name, metric in self.metrics.items():
            lines.append(f"Operation: {op_name}")
            lines.append(f"  Duration: {metric['duration_ms']}ms")
            lines.append(f"  Success: {metric['success']}")
            lines.append("")
        
        # Add latest test results if available
        if 'song_library_test' in self.metrics:
            lines.extend([
                "",
                "Song Library Performance:",
                "-" * 40
            ])
            
            test_results = self.metrics['song_library_test']
            for key, value in test_results.items():
                if isinstance(value, dict) and 'duration_ms' in value:
                    lines.append(f"{key}: {value['duration_ms']}ms")
                elif key == 'recommendations':
                    lines.append("Recommendations:")
                    for rec in value:
                        lines.append(f"  {rec}")
        
        lines.extend([
            "",
            "=" * 60,
            "End of Report", 
            "=" * 60
        ])
        
        return "\n".join(lines)


# Global instance for use throughout application
_performance_tester = None


def get_performance_tester() -> PerformanceTester:
    """Get or create global performance tester instance.
    
    Returns:
        PerformanceTester instance (singleton pattern)
    """
    global _performance_tester
    if _performance_tester is None:
        _performance_tester = PerformanceTester()
    return _performance_tester


def run_song_library_performance_test(song_count: int = None) -> Dict[str, Any]:
    """Convenience function to run song library performance test.
    
    Args:
        song_count: Number of songs to simulate in addition to actual data
        
    Returns:
        Test results dictionary
    """
    tester = get_performance_tester()
    results = tester.test_song_library_loading(song_count)
    
    # Store individual operation metrics for report generation
    for key, value in results.items():
        if isinstance(value, dict) and 'duration_ms' in value:
            tester.metrics[key] = value
    
    # Store full test results
    tester.metrics['song_library_test'] = results
    
    return results


def print_performance_recommendations():
    """Print performance recommendations based on last test."""
    tester = get_performance_tester()
    
    if 'song_library_test' in tester.metrics:
        results = tester.metrics['song_library_test']
        recommendations = results.get('recommendations', [])
        
        print("\n" + "="*50)
        print("PERFORMANCE RECOMMENDATIONS")
        print("="*50)
        
        for rec in recommendations:
            print(rec)
        
        print("="*50)
    else:
        print("No performance tests have been run yet.")
        print("Run run_song_library_performance_test() first.")