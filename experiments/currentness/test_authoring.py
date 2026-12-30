import unittest
from authoring import pairs


class Authoring(unittest.TestCase):
    def test_comparison(self):
        source = """
from a import revise
from b import show as view
def test_revision():
    revise(book())
def test_display():
    view(book(mode='explicit'))
"""

        def generate(code):
            return list(
                pairs(code, {("a", "revise"), ("b", "show")}, {("a", "revise")})
            )

        self.assertEqual(generate(source.replace("book(mode", "other(mode")), [])
        (draft,) = generate(source)
        scope = dict(book=lambda: 0, revise=lambda n: n + 1, view=lambda n: {"tone": n})
        exec(draft, scope)
        scope["test_compare_revise_view"]()
        scope["revise"] = lambda n: n
        with self.assertRaisesRegex(AssertionError, "No changed"):
            scope["test_compare_revise_view"]()

    def test_nondeterministic_fixture_does_not_fake_change(self):
        code = """from a import revise
from b import show
def test_change(): revise(book())
def test_view(): show(book())
"""
        (draft,) = pairs(code, {("a", "revise"), ("b", "show")}, {("a", "revise")})
        scope = dict(
            book=iter([1, 2]).__next__,
            revise=lambda value: value,
            show=lambda value: {"tone": value},
        )
        exec(draft, scope)
        with self.assertRaisesRegex(AssertionError, "No changed"):
            scope["test_compare_revise_show"]()
