"""Exercise version guards only in disposable directories."""

import shutil
import tempfile
import unittest
from pathlib import Path

from scripts import reference_version as version
from scripts.check_review import BASE


class VersionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = shutil.copytree(BASE, Path(tmp.name) / 'benchmark',
                                    ignore=shutil.ignore_patterns(version.LOCK))
        self.lock = self.base / version.LOCK

    def test_preview_creates_no_lock(self):
        rows, counts = version.resolve(self.base)
        self.assertEqual(len(rows), counts['retained'] + counts['proposed'])
        self.assertFalse(self.lock.exists())

    def test_verify_requires_lock(self):
        self.assertRaises(ValueError, version.verify, self.base)

    def test_wrong_digest_creates_nothing(self):
        self.assertRaises(ValueError, version.freeze, self.base, 'incorrect')
        self.assertFalse(self.lock.exists())

    def test_repeat_preserves_lock(self):
        version.freeze(self.base, version.CANDIDATE)
        saved = self.lock.read_bytes()
        version.freeze(self.base, version.CANDIDATE)
        self.assertEqual(self.lock.read_bytes(), saved)
        self.assertNotIn(b'expected_verdict', saved)

    def test_changed_lock_is_preserved_and_rejected(self):
        self.lock.write_bytes(b'{}')
        self.assertRaises(ValueError, version.freeze, self.base, version.CANDIDATE)
        self.assertEqual(self.lock.read_bytes(), b'{}')

    def test_changed_source_blocks_verification(self):
        version.freeze(self.base, version.CANDIDATE)
        with (self.base / 'inputs/transcripts.json').open('ab') as stream:
            stream.write(b' ')
        self.assertRaises(ValueError, version.verify, self.base)

    def test_symlink_cannot_create_lock_elsewhere(self):
        other = self.base.parent / 'outside'
        self.lock.symlink_to(other)
        self.assertRaises(ValueError, version.freeze, self.base, version.CANDIDATE)
        self.assertFalse(other.exists())
