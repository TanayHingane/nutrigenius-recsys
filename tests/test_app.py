import unittest

from fastapi.testclient import TestClient

from app import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_both_rankers(self):
        for method in ("keyword", "tfidf"):
            with self.subTest(method=method):
                response = self.client.get(
                    "/recommend",
                    params={"query": "chana masala", "method": method, "limit": 1},
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["method"], method)
                self.assertEqual([row["id"] for row in response.json()["results"]], ["chana"])

    def test_empty_result_and_default_ranker(self):
        response = self.client.get("/recommend", params={"query": "zzzzqzz"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["results"], [])
        self.assertEqual(response.json()["method"], "keyword")

    def test_validation(self):
        for params in ({}, {"query": "rice", "limit": 6}, {"query": "rice", "method": "minilm"}):
            with self.subTest(params=params):
                self.assertEqual(self.client.get("/recommend", params=params).status_code, 422)

    def test_health(self):
        self.assertEqual(self.client.get("/healthz").json(), {"status": "ok"})
