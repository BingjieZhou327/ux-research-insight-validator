"""Regression checks for the local app shell and previously saved workspaces."""
from html.parser import HTMLParser
import unittest
from scripts import insight as core


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.items = {}
        self.duplicates = []
        self.in_header = False
        self.header_ids = []
        self.headers = 0
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == 'header':
            self.in_header = True
            self.headers += 1
        attributes = dict(attrs)
        key = attributes.get('id')
        if key:
            if key in self.items:
                self.duplicates.append(key)
            self.items[key] = attributes
            if self.in_header:
                self.header_ids.append(key)

    def handle_endtag(self, tag):
        if tag == 'header':
            self.in_header = False


class NavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = core.html(None, 'local-test')
        cls.page = Page(cls.html)

    def test_single_header_serves_all_views(self):
        page = self.page
        self.assertEqual(page.headers, 1)
        self.assertEqual(page.duplicates, [])
        for key in ('brandHome', 'mainNav', 'homeLink', 'analysisLink',
                    'demoLink', 'resumeBtn', 'back', 'steps'):
            self.assertIn(key, page.header_ids)
        for key in ('startPage', 'sourcesPage', 'previewPage', 'desk',
                    'export', 'more', 'input'):
            self.assertIn(key, page.items)
            self.assertNotIn(key, page.header_ids)
        self.assertIn('hidden', page.items['desk'])

    def test_step_order_and_disclosure_controls(self):
        page = self.page
        steps = [page.items[k]['data-path'] for k in page.header_ids
                 if 'data-path' in page.items[k]]
        self.assertEqual(steps, ['sources', 'preview', 'review'])
        for key, panel in [('menuToggle', 'mainNav'), ('more', 'moreActions')]:
            button = page.items[key]
            self.assertEqual(button['aria-expanded'], 'false')
            self.assertEqual(button['aria-controls'], panel)
            self.assertIn('hidden', page.items[panel])
            self.assertTrue(button['aria-label'])

    def test_no_browser_storage_or_page_reload_for_navigation(self):
        for expr in ('localStorage', 'sessionStorage', 'indexedDB', 'location.reload'):
            self.assertNotIn(expr, self.html)
        self.assertIn("'popstate'", self.html)
        self.assertIn('{nav:tabID,index:position}', self.html)

    def test_standalone_reports_show_only_available_actions(self):
        report = Page(core.html(None))
        self.assertNotIn('studio', report.items)
        self.assertNotIn('hidden', report.items['desk'])
        self.assertNotIn('hidden', report.items['staticLabel'])
        for key in ('trail', 'mainNav', 'topTools', 'input', 'workspaceSave'):
            self.assertIn('hidden', report.items[key])
        self.assertIn('disabled', report.items['brandHome'])


class WorkspaceCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.audit = core.parse((core.ROOT / 'reports' /
            'insight-20261218T075221435918Z.json').read_bytes())

    def test_previous_app_can_resume_but_version_bound_cli_stays_strict(self):
        core.verify(self.audit, resume=True)
        self.assertRaises(core.Stop, core.verify, self.audit)

    def test_changed_old_manifest_is_rejected(self):
        self.audit['sha256']['scripts/insight.html'] = '0' * 64
        self.assertRaises(core.Stop, core.verify, self.audit, resume=True)

    def test_old_results_are_recomputed(self):
        self.audit['rows'][0]['finding'] = 'A replacement finding.'
        self.audit['rows_sha256'] = core.digest(self.audit['rows'])
        self.assertRaises(core.Stop, core.verify, self.audit, resume=True)
