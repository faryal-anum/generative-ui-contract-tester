import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from helpers import spec, text
from generative_ui_contract_tester.cli import main

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class CliTests(unittest.TestCase):
    def test_good_example_passes(self):
        out=io.StringIO()
        with redirect_stdout(out):
            code=main(['validate',str(EXAMPLES/'good-finance-dashboard.json'),'--config',str(EXAMPLES/'config.json'),'--tokens',str(EXAMPLES/'design-tokens.json')])
        self.assertEqual(code,0)
        self.assertIn('100/100',out.getvalue())
    def test_bad_example_fails_gate(self):
        out=io.StringIO()
        with redirect_stdout(out):
            code=main(['validate',str(EXAMPLES/'bad-generated-screen.json'),'--config',str(EXAMPLES/'config.json'),'--tokens',str(EXAMPLES/'design-tokens.json')])
        self.assertEqual(code,1)
    def test_missing_path_exit_2(self):
        err=io.StringIO()
        with redirect_stderr(err):
            code=main(['validate','/no/such/file.json'])
        self.assertEqual(code,2)
    def test_invalid_json_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.json'; p.write_text('{nope')
            with redirect_stderr(io.StringIO()):
                self.assertEqual(main(['validate',str(p)]),2)
    def test_json_format(self):
        out=io.StringIO()
        with redirect_stdout(out):
            main(['validate',str(EXAMPLES/'good-finance-dashboard.json'),'--format','json','--config',str(EXAMPLES/'config.json'),'--tokens',str(EXAMPLES/'design-tokens.json')])
        self.assertEqual(json.loads(out.getvalue())['score'],100)
    def test_markdown_format(self):
        out=io.StringIO()
        with redirect_stdout(out):
            main(['validate',str(EXAMPLES/'good-finance-dashboard.json'),'--format','markdown'])
        self.assertIn('# Generative UI',out.getvalue())
    def test_min_score_gate(self):
        out=io.StringIO()
        with redirect_stdout(out):
            code=main(['validate',str(EXAMPLES/'bad-generated-screen.json'),'--fail-on','never','--min-score','90'])
        self.assertEqual(code,1)
    def test_fail_on_never_passes(self):
        out=io.StringIO()
        with redirect_stdout(out):
            code=main(['validate',str(EXAMPLES/'bad-generated-screen.json'),'--fail-on','never'])
        self.assertEqual(code,0)
    def test_rules_command(self):
        out=io.StringIO()
        with redirect_stdout(out):
            code=main(['rules'])
        self.assertEqual(code,0)
        self.assertIn('A11Y003',out.getvalue())
    def test_directory_scan(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp,'a.json').write_text(json.dumps(spec([text()])))
            Path(tmp,'tokens.json').write_text(json.dumps({'colors':{}}))
            out=io.StringIO()
            with redirect_stdout(out):
                code=main(['validate',tmp])
            self.assertEqual(code,0)
    def test_output_file_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/'report.md'
            with redirect_stdout(io.StringIO()):
                code=main(['validate',str(EXAMPLES/'good-finance-dashboard.json'),'--format','markdown','--config',str(EXAMPLES/'config.json'),'--tokens',str(EXAMPLES/'design-tokens.json'),'-o',str(target)])
            self.assertEqual(code,0)
            self.assertIn('Contract Report',target.read_text())
    def test_bad_config_exit_2(self):
        err=io.StringIO()
        with redirect_stderr(err):
            code=main(['validate',str(EXAMPLES/'good-finance-dashboard.json'),'--config','/no/config.json'])
        self.assertEqual(code,2)


if __name__ == "__main__":
    unittest.main()
