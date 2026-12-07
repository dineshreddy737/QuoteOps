"""Vercel serverless endpoint for the fictional quote comparison."""
from http.server import BaseHTTPRequestHandler
import json
from decimal import Decimal
from compare_quotes import compare_quotes


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length <= 0 or length > 65536:
                raise ValueError('Invalid request size')
            body = json.loads(self.rfile.read(length), parse_float=Decimal)
            result = compare_quotes(body['request'], body['quotes'])
            output = json.dumps(result, default=str).encode('utf-8')
            self.send_response(200)
        except (ValueError, KeyError, TypeError, AttributeError):
            output = b'{"error":"Invalid quote request"}'
            self.send_response(400)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(output)
