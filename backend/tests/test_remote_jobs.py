import unittest

from services.remote_jobs import _location_matches, _normalize_job


class RemoteJobsTests(unittest.TestCase):
    def test_normalizes_matching_remote_listing_and_preserves_provider_link(self):
        job = _normalize_job({
            'id': 'job-123',
            'position': 'Python Developer',
            'company': 'Example Corp',
            'location': 'Worldwide',
            'tags': ['Python', 'Flask'],
            'description': '<p>Build APIs with Python.</p>',
            'date': '2026-12-24T05:40:21+00:00',
            'url': 'https://remoteOK.com/remote-jobs/python-developer-123',
        }, ['Python', 'SQL'], 'India, Chennai')

        self.assertIsNotNone(job)
        self.assertEqual(job['company'], 'Example Corp')
        self.assertEqual(job['location'], 'Worldwide')
        self.assertEqual(job['matched_skills'], ['Python'])
        self.assertEqual(job['match_score'], 50)
        self.assertEqual(job['job_url'], 'https://remoteOK.com/remote-jobs/python-developer-123')

    def test_excludes_a_listing_restricted_to_another_location(self):
        job = _normalize_job({
            'id': 'job-456',
            'position': 'Engineer',
            'company': 'Example Corp',
            'location': 'US Only',
            'url': 'https://remoteok.com/remote-jobs/engineer-456',
        }, ['Python'], 'India, Chennai')

        self.assertIsNone(job)

    def test_rejects_non_provider_links(self):
        job = _normalize_job({
            'id': 'job-789',
            'position': 'Engineer',
            'company': 'Example Corp',
            'location': 'Worldwide',
            'url': 'https://example.com/job/789',
        }, [], 'India, Chennai')

        self.assertIsNone(job)

    def test_rejects_untrusted_job_ids(self):
        job = _normalize_job({
            'id': 'job" onmouseover="alert(1)',
            'position': 'Engineer',
            'company': 'Example Corp',
            'location': 'Worldwide',
            'url': 'https://remoteok.com/remote-jobs/engineer-789',
        }, [], 'India, Chennai')

        self.assertIsNone(job)

    def test_includes_unrestricted_remote_roles_but_not_unknown_localities(self):
        self.assertTrue(_location_matches('Remote', 'India, Chennai'))
        self.assertTrue(_location_matches('APAC', 'India, Chennai'))
        self.assertFalse(_location_matches('Germany', 'India, Chennai'))
        self.assertFalse(_location_matches('Remote (US Only)', 'India, Chennai'))


if __name__ == '__main__':
    unittest.main()
