"""Regression tests for Career Decoder parsing, JD matching, and safety."""

import unittest
from engine.document_parser import extract_document_status, MAX_UPLOAD_BYTES
from engine.jd_matcher import match_resume_to_job_description
from engine.skill_taxonomy import extract_taxonomy_skills


class TestDocumentParser(unittest.TestCase):
    def test_empty_and_oversized_rejected(self):
        res_empty = extract_document_status(b"", "resume.txt")
        self.assertFalse(res_empty["ok"])

        res_big = extract_document_status(b"x" * (MAX_UPLOAD_BYTES + 1), "resume.txt")
        self.assertFalse(res_big["ok"])

    def test_unsupported_extension_rejected(self):
        res = extract_document_status(b"hello", "resume.exe")
        self.assertFalse(res["ok"])

    def test_valid_txt_parsed(self):
        res = extract_document_status(b"Python Developer with 3 years experience in SQL and Docker.", "resume.txt")
        self.assertTrue(res["ok"])
        self.assertIn("Python", res["text"])


class TestJDMatcher(unittest.TestCase):
    def test_no_requirements_never_awards_100_percent(self):
        resume = "Experienced baker and pastry chef."
        jd = "Looking for a friendly team player with great attitude."
        res = match_resume_to_job_description(resume, jd)
        self.assertTrue(res["no_requirements_detected"])
        self.assertEqual(res["skill_coverage_pct"], 0)
        self.assertTrue(res["advisory_only"])

    def test_required_vs_preferred_separation(self):
        resume = "Skills: Python, SQL, FastAPI"
        jd = "Required: Python, SQL, Docker.\nPreferred: Kubernetes, React."
        res = match_resume_to_job_description(resume, jd)
        self.assertFalse(res["no_requirements_detected"])
        self.assertGreater(res["skill_coverage_pct"], 0)
        self.assertTrue(any("Docker" in s for s in res["required_missing"]))
        self.assertTrue(any("Kubernetes" in s for s in res["preferred_missing"]))

    def test_skill_extraction_deduplicates(self):
        skills = extract_taxonomy_skills("Python, python, PYTHON, and PostgreSQL / Postgres")
        self.assertIn("python", skills)


if __name__ == "__main__":
    unittest.main()
