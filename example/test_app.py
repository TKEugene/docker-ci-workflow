import os
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from app import Handler, database_ok


class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f'http://127.0.0.1:{cls.server.server_address[1]}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def status(self, path):
        try:
            return urllib.request.urlopen(self.base + path).status
        except urllib.error.HTTPError as error:
            return error.code

    def test_pages(self):
        self.assertEqual(self.status('/'), 200)
        self.assertEqual(self.status('/healthz'), 200)
        self.assertEqual(self.status('/nope'), 404)

    @unittest.skipUnless(os.environ.get('DATABASE_HOST'), 'no database configured')
    def test_database(self):
        self.assertTrue(database_ok())


if __name__ == '__main__':
    unittest.main()
