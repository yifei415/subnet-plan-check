import unittest
from io import StringIO

from check_plan import audit


def check(rows):
    return audit(StringIO("domain,name,cidr\n" + rows))


class PlanTests(unittest.TestCase):
    def test_adjacent_subnets(self):
        self.assertEqual(check("a,x,192.0.2.0/25\na,y,192.0.2.128/25"), [])

    def test_duplicate_and_nested_prefixes(self):
        issues = check("a,x,192.0.2.0/24\na,y,192.0.2.0/24\na,z,192.0.2.0/25")
        self.assertEqual([i["kind"] for i in issues], ["duplicate", "overlap", "overlap"])
        self.assertEqual(issues[-1]["other_line"], 3)

    def test_domains_and_address_families_are_independent(self):
        self.assertEqual(check("a,x,192.0.2.0/24\nb,y,192.0.2.0/24\na,z,2001:db8::/32"), [])

    def test_ipv6_containment(self):
        issues = check("a,x,2001:db8::/32\na,y,2001:db8:1::/48")
        self.assertEqual(issues[0]["kind"], "overlap")

    def test_invalid_rows_do_not_hide_later_issues(self):
        issues = check("a,x,192.0.2.1/24\na,x,192.0.2.1\na,x,\na,x,::/0\na,y,::/0")
        self.assertEqual([i["line"] for i in issues], [2, 3, 4, 6])

    def test_missing_header(self):
        with self.assertRaises(ValueError):
            audit(StringIO("name,cidr\n"))
