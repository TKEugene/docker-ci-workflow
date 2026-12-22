"""A tiny web app used to exercise the workflow: one page, a health check and a database check."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pymysql


def database_ok():
    connection = pymysql.connect(
        host=os.environ['DATABASE_HOST'], user=os.environ['DATABASE_USER'],
        password=os.environ['DATABASE_PASSWORD'], database=os.environ['DATABASE_NAME'], connect_timeout=3)
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
            return cursor.fetchone() == (1,)
    finally:
        connection.close()


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == '/':
            self.reply(200, {'hello': 'world'})
        elif self.path == '/healthz':  # no database here: a database blip must not restart the app
            self.reply(200, {'status': 'ok'})
        elif self.path == '/db':
            try:
                self.reply(200 if database_ok() else 500, {'database': 'ok'})
            except pymysql.MySQLError:
                self.reply(503, {'database': 'unavailable'})
        else:
            self.reply(404, {'error': 'not found'})

    def log_message(self, *args):
        pass


def main():
    ThreadingHTTPServer(('0.0.0.0', int(os.environ.get('PORT', 8000))), Handler).serve_forever()


if __name__ == '__main__':
    main()
