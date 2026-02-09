#!/usr/bin/env python3
"""
Simple HTTP server for the Anthropic Token Tracker dashboard.
Serves the HTML dashboard and provides API endpoints for usage data.
"""

import http.server
import json
import socketserver
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from scripts.usage_tracker import AnthropicUsageTracker


class DashboardRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # Initialize the tracker
        self.tracker = AnthropicUsageTracker()
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        
        # API endpoints
        if parsed_path.path.startswith('/api/'):
            self.handle_api_request(parsed_path)
        else:
            # Serve static files
            if self.path == '/' or self.path == '':
                self.path = '/dashboard/index.html'
            super().do_GET()
    
    def handle_api_request(self, parsed_path):
        """Handle API requests"""
        endpoint = parsed_path.path.replace('/api/', '')
        
        try:
            if endpoint == 'current':
                data = self.tracker.get_current_usage()
            elif endpoint == 'daily':
                days = int(parse_qs(parsed_path.query).get('days', [7])[0])
                data = self.tracker.get_daily_stats(days)
            elif endpoint == 'models':
                days = int(parse_qs(parsed_path.query).get('days', [7])[0])
                data = self.tracker.get_model_breakdown(days)
            elif endpoint == 'suggestions':
                data = {'suggestions': self.tracker.get_optimization_suggestions()}
            elif endpoint == 'log':
                # Example endpoint for logging usage
                # In production, this would require authentication
                data = {'status': 'Use POST to log usage'}
            else:
                data = {'error': 'Unknown endpoint'}
            
            self.send_json_response(data)
            
        except Exception as e:
            self.send_json_response({'error': str(e)}, status_code=500)
    
    def do_POST(self):
        """Handle POST requests for logging usage"""
        if self.path == '/api/log':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode('utf-8'))
                
                # Log the usage
                self.tracker.log_usage(
                    model=data.get('model', 'unknown'),
                    input_tokens=data.get('input_tokens', 0),
                    output_tokens=data.get('output_tokens', 0),
                    session_id=data.get('session_id'),
                    context_used=data.get('context_used', 0),
                    context_limit=data.get('context_limit', 200000),
                    session_type=data.get('session_type', 'api')
                )
                
                self.send_json_response({'status': 'logged'})
                
            except Exception as e:
                self.send_json_response({'error': str(e)}, status_code=400)
        else:
            self.send_json_response({'error': 'Not found'}, status_code=404)
    
    def send_json_response(self, data, status_code=200):
        """Send JSON response"""
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')  # Enable CORS
        self.end_headers()
        
        response = json.dumps(data, indent=2)
        self.wfile.write(response.encode('utf-8'))
    
    def log_message(self, format, *args):
        """Override to customize logging"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] {format % args}")


def start_dashboard_server(port=8080):
    """Start the dashboard server"""
    print(f"Starting Anthropic Token Tracker Dashboard on port {port}")
    print(f"Open your browser to: http://localhost:{port}")
    print("Press Ctrl+C to stop")
    
    try:
        with socketserver.TCPServer(("", port), DashboardRequestHandler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\\nShutting down dashboard server")
    except Exception as e:
        print(f"Error starting server: {e}")


if __name__ == "__main__":
    import sys
    
    port = 8080
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("Invalid port number. Using default 8080.")
    
    start_dashboard_server(port)