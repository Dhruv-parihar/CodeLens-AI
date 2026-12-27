import unittest

from backend.repository import is_github_url


class TestRepository(unittest.TestCase):

    def test_valid_url(self):
        self.assertTrue(
            is_github_url(
                "https://github.com/Dhruv-parihar/brick-breaker-java"
            )
        )

    def test_git_suffix(self):
        self.assertTrue(
            is_github_url("https://github.com/user/project.git")
        )

    def test_invalid_url(self):
        self.assertFalse(
            is_github_url("https://example.com/user/project")
        )

    def test_incomplete_url(self):
        self.assertFalse(
            is_github_url("https://github.com/user")
        )

    def test_invalid_input(self):
        self.assertFalse(
            is_github_url("random-text")
        )


if __name__ == "__main__":
    unittest.main()
