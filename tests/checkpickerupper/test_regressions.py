import unittest

import blockers
import build
import check_report

PAGE = '<h2 id="a">A</h2>'


class Build(unittest.TestCase):
    def test_code_that_looks_like_a_handler_is_accepted(self):
        build.check_body(PAGE + "<pre><code>const online = true; // javascript: &lt;script&gt;</code></pre>")
        build.check_body(PAGE + '<a href="https://github.com/o/r/pull/1">PR</a>')

    def test_active_or_remote_markup_is_refused(self):
        for bad in ("<svg/onload=alert(1)>", "<img src=x.png/ onerror=1>", '<meta http-equiv="refresh" content="0">',
                    '<a href="java&#9;script:x">x</a>', '<img srcset="a.png 1x, https://e.example/b.png 2x">',
                    '<svg><image href="//e.example/x.png"/></svg>', '<div style="background:url(https://e.example/x)">'):
            with self.subTest(bad=bad), self.assertRaises(build.BuildError):
                build.check_body(PAGE + bad)

    def test_placeholders_in_input_stay_literal(self):
        page = build.render_html("about {{BODY}}", "", PAGE, None)
        self.assertIn("about {{BODY}}", page)
        self.assertEqual(page.count(PAGE), 1)


class Blockers(unittest.TestCase):
    def test_a_title_containing_the_separator_keeps_the_reason(self):
        ref = blockers.Ref("o/r", 5)
        line = blockers.format_line(ref, "Fix parse(): crash", "needs the table", "o/r")
        self.assertEqual(blockers.reason_of(line), "needs the table")


class Report(unittest.TestCase):
    def test_standard_names_are_not_ticket_keys(self):
        self.assertFalse(check_report.opens_with_reference("SHA-256 checksums are now verified"))
        self.assertTrue(check_report.opens_with_reference("ABC-12 login works"))

    def test_a_different_fence_does_not_close_a_block(self):
        self.assertEqual(check_report.reference_led_lines("~~~\n```\n#1 quoted\n~~~\n"), [])
