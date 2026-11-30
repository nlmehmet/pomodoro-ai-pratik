from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from fastapi.testclient import TestClient
from main import create_app


class TaskApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "tasks.sqlite3"
        self.client = TestClient(create_app(self.path))
        self.addCleanup(self.client.close)

    def test_create_list_and_persist_completion(self):
        self.assertEqual(self.client.get("/tasks").json(), [])
        response = self.client.post("/tasks", json={"title": "  Study  "})
        self.assertEqual(response.status_code, 201)
        task = response.json()
        self.assertEqual(task["title"], "Study")
        self.assertFalse(task["completed"])
        response = self.client.patch(f"/tasks/{task['id']}", json={"completed": True})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["completed"])
        with TestClient(create_app(self.path)) as reopened:
            self.assertEqual(reopened.get("/tasks").json(), [response.json()])
            self.assertFalse(reopened.patch(f"/tasks/{task['id']}", json={"completed": False}).json()["completed"])

    def test_reject_invalid_title(self):
        for title in ("", "   ", "a" * 201):
            self.assertEqual(self.client.post("/tasks", json={"title": title}).status_code, 422)
        self.assertEqual(self.client.get("/tasks").json(), [])

    def test_missing_task_and_strict_boolean(self):
        self.assertEqual(self.client.patch("/tasks/42", json={"completed": True}).status_code, 404)
        self.assertEqual(self.client.patch("/tasks/42", json={"completed": "true"}).status_code, 422)


if __name__ == "__main__":
    unittest.main()
