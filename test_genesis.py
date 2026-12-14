import unittest
from dataclasses import replace
from genesis import append, checkpoint, current, verify


class GenesisTest(unittest.TestCase):
    def setUp(self):
        self.before = append((), "badge", "blue")
        self.after = append(self.before, "badge", "green")
        self.anchor = checkpoint(self.after)

    def test_correction_preserves_original(self):
        self.assertEqual(self.after[0].value, "blue")
        self.assertEqual(current(self.after, self.anchor), {"badge": "green"})

    def test_unanchored_tail_is_not_trusted(self):
        self.assertEqual(current(self.after, checkpoint(self.before)), {"badge": "blue"})

    def test_altered_entry(self):
        self.assertFalse(verify((replace(self.after[0], value="red"), self.after[1]), self.anchor))

    def test_truncation_and_reordering(self):
        self.assertFalse(verify(self.before, self.anchor))
        self.assertFalse(verify(self.after[::-1], self.anchor))

    def test_recomputed_history_needs_independent_anchor(self):
        rewrite = append(append((), "badge", "red"), "badge", "green")
        self.assertFalse(verify(rewrite, self.anchor))
        self.assertTrue(verify(rewrite, checkpoint(rewrite)))


if __name__ == "__main__":
    unittest.main()
