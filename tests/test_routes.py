import os
import sys
import unittest
import json

# Add parent directory to path for import
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), os.pardir))

from app import app, db
from app.models import Menu

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEST_DB = os.path.join(BASE_DIR, 'test.db')


class BasicTests(unittest.TestCase):

    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = \
            os.environ.get('TEST_DATABASE_URL') or \
            'sqlite:///' + TEST_DB
        self.app = app.test_client()
        self.ctx = app.app_context()
        self.ctx.push()
        db.drop_all()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)

    def test_home(self):
        response = self.app.get('/', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/json')
        body = json.loads(response.data)
        self.assertEqual(body['status'], 'ok')

    def test_menu_empty(self):
        response = self.app.get('/menu', follow_redirects=True)
        self.assertEqual(response.status_code, 404)

    def test_menu_item(self):
        test_name = "test"
        test_item = Menu(name=test_name)
        db.session.add(test_item)
        db.session.commit()
        response = self.app.get('/menu', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/json')
        body = json.loads(response.data)
        self.assertTrue('today_special' in body)
        self.assertEqual(body['today_special'], test_name)

    def test_add_menu_item_success(self):
        response = self.app.post(
            '/menu',
            data=json.dumps({'name': 'Spicy Chicken Kottu'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        body = json.loads(response.data)
        self.assertEqual(body['name'], 'Spicy Chicken Kottu')

        # Verify GET /menu now returns the newly created item
        get_response = self.app.get('/menu')
        self.assertEqual(get_response.status_code, 200)
        get_body = json.loads(get_response.data)
        self.assertEqual(get_body['today_special'], 'Spicy Chicken Kottu')

    def test_add_menu_item_validation_error(self):
        response = self.app.post(
            '/menu',
            data=json.dumps({'name': '   '}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        body = json.loads(response.data)
        self.assertIn('error', body)

if __name__ == "__main__":
    unittest.main()