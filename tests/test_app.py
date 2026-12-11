import unittest

from app import create_app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.client = create_app("sqlite://").test_client()

    def login(self):
        return self.client.post("/api/login", json={"username": "admin", "password": "admin123"})

    def test_auth(self):
        self.assertEqual(self.client.get("/api/students").status_code, 401)
        self.assertEqual(self.client.post("/api/login", json={"username": "admin", "password": "x"}).status_code, 401)
        self.assertEqual(self.login().status_code, 200)
        self.client.post("/api/logout")
        self.assertEqual(self.client.get("/api/me").status_code, 401)

    def test_search_sort_range(self):
        self.login()
        self.assertEqual(self.client.get("/api/students?search=diya").json["total"], 1)
        values = [r["cgpa"] for r in self.client.get("/api/students?min=7&max=8&sort=cgpa&order=desc").json["rows"]]
        self.assertTrue(values)
        self.assertEqual(values, sorted(values, reverse=True))
        self.assertTrue(all(7 <= v <= 8 for v in values))

    def test_crud(self):
        self.login()
        samples = {
            "students": {"roll_no": "S9", "name": "Test", "email": "t@c.edu", "department": "CSE", "year": 2, "cgpa": 8},
            "faculty": {"emp_id": "F9", "name": "Test", "email": "t@c.edu", "department": "CSE", "designation": "Professor", "experience": 5},
        }
        for name, data in samples.items():
            created = self.client.post(f"/api/{name}", json=data)
            self.assertEqual(created.status_code, 200)
            self.assertEqual(self.client.post(f"/api/{name}", json=data).status_code, 409)
            url = f"/api/{name}/{created.json['id']}"
            self.assertEqual(self.client.put(url, json={**data, "name": "New"}).json["name"], "New")
            self.assertEqual(self.client.put(url, json={**data, "name": ""}).status_code, 400)
            self.assertEqual(self.client.delete(url).status_code, 200)
            self.assertEqual(self.client.delete(url).status_code, 404)


if __name__ == "__main__":
    unittest.main()
