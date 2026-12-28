import json
import unittest
from helpers import button, node, rule_ids, spec, text, token_config, validate
from generative_ui_contract_tester import Config, contrast_ratio, parse_color, relative_luminance, validate_spec
from generative_ui_contract_tester.models import Finding, Report, Severity
from generative_ui_contract_tester.report import render
from generative_ui_contract_tester.rules import RULES


class ContrastTests(unittest.TestCase):
    def test_black_on_white_is_21(self):
        self.assertAlmostEqual(contrast_ratio('#000000','#ffffff'),21.0,places=1)
    def test_white_on_white_is_1(self):
        self.assertAlmostEqual(contrast_ratio('#ffffff','#ffffff'),1.0,places=2)
    def test_ratio_is_symmetric(self):
        self.assertAlmostEqual(contrast_ratio('#123456','#fedcba'),contrast_ratio('#fedcba','#123456'))
    def test_short_hex_parsed(self):
        self.assertEqual(parse_color('#fff'),(255,255,255))
    def test_long_hex_parsed(self):
        self.assertEqual(parse_color('#1d4ed8'),(29,78,216))
    def test_alpha_hex_parsed(self):
        self.assertEqual(parse_color('#1d4ed8ff'),(29,78,216))
    def test_rgb_function_parsed(self):
        self.assertEqual(parse_color('rgb(10, 20, 30)'),(10,20,30))
    def test_named_white_parsed(self):
        self.assertEqual(parse_color('white'),(255,255,255))
    def test_garbage_color_none(self):
        self.assertIsNone(parse_color('banana'))
    def test_non_string_color_none(self):
        self.assertIsNone(parse_color(42))
    def test_unparsable_ratio_none(self):
        self.assertIsNone(contrast_ratio('banana','#fff'))
    def test_luminance_white(self):
        self.assertAlmostEqual(relative_luminance((255,255,255)),1.0,places=3)
    def test_luminance_black(self):
        self.assertAlmostEqual(relative_luminance((0,0,0)),0.0,places=3)
    def test_known_grey_ratio(self):
        self.assertAlmostEqual(contrast_ratio('#767676','#ffffff'),4.54,delta=0.05)

class ConfigTests(unittest.TestCase):
    def test_defaults_sane(self):
        c=Config()
        self.assertEqual(c.min_touch_target,44)
        self.assertIn('Button',c.allowed_components)
    def test_from_dict_thresholds(self):
        c=Config.from_dict({'max_depth':5,'min_contrast':7.0})
        self.assertEqual((c.max_depth,c.min_contrast),(5,7.0))
    def test_from_dict_domains_lowercased(self):
        c=Config.from_dict({'allowed_domains':['Example.COM']})
        self.assertEqual(c.allowed_domains,('example.com',))
    def test_from_dict_components(self):
        c=Config.from_dict({'allowed_components':['Screen']})
        self.assertEqual(c.allowed_components,frozenset({'Screen'}))
    def test_from_dict_tokens(self):
        c=Config.from_dict({'tokens':{'colors':{'ink':'#000000'},'spacing':[4,8]}})
        self.assertIn('#000000',c.token_colors)
        self.assertIn(8.0,c.token_spacing)
    def test_token_dict_values(self):
        c=Config(); c.apply_tokens({'radius':{'sm':8,'lg':16}})
        self.assertEqual(c.token_radius,frozenset({8.0,16.0}))
    def test_bad_config_raises(self):
        self.assertRaises(ValueError, Config.from_dict, [1])
    def test_empty_tokens_ignored(self):
        c=Config(); c.apply_tokens({})
        self.assertEqual(c.token_colors,frozenset())

class ScoringTests(unittest.TestCase):
    def test_clean_score_100(self):
        r=validate([text(),button()])
        self.assertEqual((r.score,r.grade),(100,'A'))
    def test_error_deducts(self):
        r=validate([node('Image',{'src':'/a.png'})])
        self.assertLess(r.score,100)
    def test_score_floor_zero(self):
        r=Report('x','x',findings=[Finding(f'R{i}',Severity.ERROR,'a','$','m') for i in range(50)])
        self.assertEqual(r.score,0)
    def test_per_rule_cap(self):
        one=Report('x','x',findings=[Finding('A11Y001',Severity.ERROR,'a','$','m')]*10)
        self.assertEqual(one.score,73)
    def test_grade_bands(self):
        self.assertEqual(Report('x','x').grade,'A')
    def test_gate_error_fails(self):
        r=validate([node('Image',{'src':'/a.png'})])
        self.assertFalse(r.gate_passes('error'))
    def test_gate_never_passes(self):
        r=validate([node('Image',{'src':'/a.png'})])
        self.assertTrue(r.gate_passes('never'))
    def test_gate_min_score(self):
        r=validate([text()])
        self.assertTrue(r.gate_passes('error',min_score=90))
        self.assertFalse(r.gate_passes('error',min_score=101))
    def test_gate_warning_threshold(self):
        b=button(style={'width':24,'height':24})
        r=validate([b])
        self.assertTrue(r.gate_passes('error'))
        self.assertFalse(r.gate_passes('warning'))
    def test_counts_by_severity(self):
        r=validate([node('Image',{'src':'/a.png'})])
        self.assertEqual(r.errors,1)
    def test_findings_sorted_errors_first(self):
        r=validate([button(style={'width':24,'height':24}),node('Image',{'src':'/a.png'})])
        self.assertEqual(r.findings[0].severity,Severity.ERROR)
    def test_to_dict_shape(self):
        d=validate([text()]).to_dict()
        self.assertEqual(d['score'],100)
        self.assertIn('summary',d)
    def test_catalogue_has_40_plus_rules(self):
        self.assertGreaterEqual(len(RULES),40)
    def test_every_rule_has_summary(self):
        self.assertTrue(all(s for _,_,s in RULES.values()))

class ReportTests(unittest.TestCase):
    def test_text_report_clean(self):
        out=render(validate([text()]),'text')
        self.assertIn('100/100',out)
    def test_text_report_lists_rule(self):
        out=render(validate([node('Image',{'src':'/a.png'})]),'text')
        self.assertIn('A11Y002',out)
    def test_json_report_parses(self):
        data=json.loads(render(validate([text()]),'json'))
        self.assertEqual(data['grade'],'A')
    def test_markdown_report_table(self):
        out=render(validate([node('Image',{'src':'/a.png'})]),'markdown')
        self.assertIn('| Severity |',out)
    def test_markdown_clean(self):
        out=render(validate([text()]),'markdown')
        self.assertIn('safe to render',out)
    def test_html_report_standalone(self):
        out=render(validate([text()]),'html')
        self.assertIn('<!DOCTYPE html>',out)
    def test_html_escapes_title(self):
        s=spec([text()]); s['title']='<script>x</script>'
        out=render(validate_spec(s),'html')
        self.assertNotIn('<script>x',out)
    def test_sarif_shape(self):
        data=json.loads(render(validate([node('Image',{'src':'/a.png'})]),'sarif'))
        self.assertEqual(data['version'],'2.1.0')
        self.assertEqual(data['runs'][0]['results'][0]['ruleId'],'A11Y002')
    def test_sarif_clean_has_no_results(self):
        data=json.loads(render(validate([text()]),'sarif'))
        self.assertEqual(data['runs'][0]['results'],[])
    def test_unknown_format_raises(self):
        self.assertRaises(ValueError, render, validate([text()]), 'yaml')


if __name__ == "__main__":
    unittest.main()
