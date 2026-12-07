from http.server import BaseHTTPRequestHandler
import base64
import binascii
import json
from quote_extraction import extract_pdf

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length < 1 or length > 4200000:
                raise ValueError('PDF must be smaller than 3 MB.')
            data = json.loads(self.rfile.read(length))
            raw = base64.b64decode(data['pdf'], validate=True)
            if len(raw) > 3000000:
                raise ValueError('PDF must be smaller than 3 MB.')
            output = extract_pdf(raw, use_ai=data.get('use_ai') is True)
            code = 200
        except (ValueError, KeyError, TypeError, binascii.Error) as exc:
            output = {'error': str(exc) or 'Invalid PDF request.'}; code = 400
        self.send_response(code)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(json.dumps(output).encode())
