import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "skills", "sell-out-analyst", "scripts", "sellout.py")
EXAMPLE = os.path.join(HERE, "..", "examples", "weekly-sell-out.csv")
HEAD = "Week,Account,SKU,Opening stock,Sell-in units,Sell-out units\n"


def run(source, *args):
    path = source
    if "\n" in source:
        f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        f.write(source)
        f.close()
        path = f.name
    done = subprocess.run([sys.executable, SCRIPT, path, *args], capture_output=True, text=True, encoding="utf-8")
    if path != source:
        os.unlink(path)
    return done.returncode, done.stdout + done.stderr


class SellOut(unittest.TestCase):
    def test_worked_example(self):
        code, out = run(HEAD + "W1,A,X,120,60,45\n", "--target", "6", "--lead", "2")
        self.assertEqual(code, 0, out)
        self.assertIn("| A | X | 120 | 60 | 45 | 135 | 25.0% | 3.0 |  |", out)
        self.assertIn("| A | X | 45.0 | 135 | 225 |", out)

    def test_example_file(self):
        code, out = run(EXAMPLE)
        self.assertEqual(code, 0, out)
        self.assertIn("558 units, +4.3% against 2027-W03 (535)", out)
        self.assertIn("| Kiosk Group | Oat Latte 250ml | 203 | 0 | 0 | 203 | 0.0% | No sales | No sales |", out)

    def test_flags_use_strict_limits(self):
        _, out = run(HEAD + "W1,A,X,90,0,10\nW1,A,Y,91,0,10\nW1,A,Z,30,0,10\nW1,A,Q,29,0,10\nW1,A,E,0,0,0\n")
        self.assertIn("| 80 | 11.1% | 8.0 |  |", out)
        self.assertIn("| 81 | 11.0% | 8.1 | Overstock |", out)
        self.assertIn("| 20 | 33.3% | 2.0 |  |", out)
        self.assertIn("| 19 | 34.5% | 1.9 | Restock |", out)
        self.assertIn("| A | E | 0 | 0 | 0 | 0 | n/a | No sales | Out of stock |", out)

    def test_data_checks(self):
        data = HEAD + "W9,A,X,10,0,2\nW9,A,Y,5,0,1\nW10,A,X,20,0,30\nW10,A,X,1,1,1\nW10,B,X,,0,1\n"
        _, out = run(data)
        self.assertIn("# Sell-out report, W10", out)
        self.assertIn("A, Y was in W9 but is missing in W10", out)
        self.assertIn("opening stock is 20, but W9 closed at 8 (difference +12)", out)
        self.assertIn("more units sold than were available", out)
        self.assertIn("same week, account and SKU", out)
        self.assertIn("no number in 'Opening stock'", out)

    def test_number_formats(self):
        data = ("Week;Store;Product;Opening;Received;Units sold;ASP\n"
                "W1;A;X;1.250;0;250;1.234,50\n")
        _, out = run(data)
        self.assertIn("| A | X | 1,250 | 0 | 250 | 1,000 |", out)
        self.assertIn("Sell-out value: 308,625.00", out)

    def test_missing_column_and_map(self):
        data = "Week,Account,SKU,Opening stock,Sell-in units,Pcs\nW1,A,X,10,0,5\n"
        code, out = run(data)
        self.assertNotEqual(code, 0)
        self.assertIn("Missing columns: sell_out", out)
        code, out = run(data, "--map", "sell_out=Pcs")
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
