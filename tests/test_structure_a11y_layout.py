import unittest
from helpers import button, node, rule_ids, spec, text, token_config, validate
from generative_ui_contract_tester import validate_spec, Config


class StructureTests(unittest.TestCase):
    def test_clean_screen_has_no_findings(self):
        self.assertEqual(rule_ids([text(), button()]), [])
    def test_missing_root(self):
        r=validate_spec({'spec_version':'1.0'})
        self.assertIn('STRUCT001',[f.rule_id for f in r.findings])
    def test_spec_not_object(self):
        r=validate_spec([1,2])
        self.assertIn('STRUCT005',[f.rule_id for f in r.findings])
    def test_unknown_component(self):
        self.assertIn('STRUCT002', rule_ids([node('SparkleWidget')]))
    def test_known_component_ok(self):
        self.assertNotIn('STRUCT002', rule_ids([node('Card',children=[text()])]))
    def test_custom_allowlist(self):
        cfg=Config(); cfg.allowed_components=frozenset({'Screen','Text'})
        self.assertIn('STRUCT002', rule_ids([button()], cfg))
    def test_missing_id(self):
        n=text(); del n['id']
        self.assertIn('STRUCT003', rule_ids([n]))
    def test_duplicate_id(self):
        a=text(); b=text(); b['id']=a['id']
        self.assertIn('STRUCT004', rule_ids([a,b]))
    def test_unique_ids_ok(self):
        self.assertNotIn('STRUCT004', rule_ids([text(),text()]))
    def test_children_not_list(self):
        n=node('Card',children='nope')
        self.assertIn('STRUCT005', rule_ids([n]))
    def test_node_not_object(self):
        self.assertIn('STRUCT005', rule_ids(['oops']))
    def test_missing_type(self):
        n=text(); del n['type']
        self.assertIn('STRUCT005', rule_ids([n]))
    def test_bad_spec_version(self):
        self.assertIn('STRUCT006', rule_ids([text()], spec_version='9.9'))
    def test_missing_spec_version(self):
        s=spec([text()]); del s['spec_version']
        r=validate_spec(s)
        self.assertIn('STRUCT006',[f.rule_id for f in r.findings])
    def test_good_spec_version(self):
        self.assertNotIn('STRUCT006', rule_ids([text()]))
    def test_root_not_screen(self):
        s=spec([text()]); s['root']['type']='Column'
        r=validate_spec(s)
        self.assertIn('STRUCT007',[f.rule_id for f in r.findings])
    def test_root_page_ok(self):
        s=spec([text()]); s['root']['type']='Page'
        r=validate_spec(s)
        self.assertNotIn('STRUCT007',[f.rule_id for f in r.findings])
    def test_empty_container(self):
        self.assertIn('STRUCT008', rule_ids([node('Card',children=[])]))
    def test_filled_container_ok(self):
        self.assertNotIn('STRUCT008', rule_ids([node('Card',children=[text()])]))
    def test_node_count_tracked(self):
        r=validate([text(),text()])
        self.assertEqual(r.node_count,3)
    def test_depth_tracked(self):
        deep=node('Card',children=[node('Card',children=[text()])])
        self.assertEqual(validate([deep]).max_depth,4)

class AccessibilityTests(unittest.TestCase):
    def test_button_without_label(self):
        self.assertIn('A11Y001', rule_ids([button(label='')]))
    def test_button_with_label_ok(self):
        self.assertNotIn('A11Y001', rule_ids([button()]))
    def test_icon_button_needs_label(self):
        self.assertIn('A11Y001', rule_ids([node('IconButton',{'role':'button','style':{'width':48,'height':48}})]))
    def test_image_without_alt(self):
        self.assertIn('A11Y002', rule_ids([node('Image',{'src':'/a.png'})]))
    def test_image_with_alt_ok(self):
        self.assertNotIn('A11Y002', rule_ids([node('Image',{'src':'/a.png','alt':'A chart'})]))
    def test_decorative_image_ok(self):
        self.assertNotIn('A11Y002', rule_ids([node('Image',{'src':'/a.png','decorative':True})]))
    def test_low_contrast(self):
        self.assertIn('A11Y003', rule_ids([text(style={'color':'#bbbbbb','background':'#ffffff','font_size':16})]))
    def test_good_contrast_ok(self):
        self.assertNotIn('A11Y003', rule_ids([text(style={'color':'#0f172a','background':'#ffffff','font_size':16})]))
    def test_large_text_lower_bar(self):
        self.assertNotIn('A11Y003', rule_ids([text(style={'color':'#8a8a8a','background':'#ffffff','font_size':24})]))
    def test_small_text_same_color_fails(self):
        self.assertIn('A11Y003', rule_ids([text(style={'color':'#8a8a8a','background':'#ffffff','font_size':14})]))
    def test_tiny_touch_target(self):
        self.assertIn('A11Y004', rule_ids([button(style={'width':24,'height':24})]))
    def test_good_touch_target_ok(self):
        self.assertNotIn('A11Y004', rule_ids([button()]))
    def test_duplicate_focus_order(self):
        self.assertIn('A11Y005', rule_ids([button(focus_order=1),button(focus_order=1)]))
    def test_negative_focus_order(self):
        self.assertIn('A11Y005', rule_ids([button(focus_order=-1)]))
    def test_unique_focus_order_ok(self):
        self.assertNotIn('A11Y005', rule_ids([button(focus_order=1),button(focus_order=2)]))
    def test_heading_skip(self):
        h1=node('Heading',{'text':'A','text_key':'a','level':1}); h3=node('Heading',{'text':'B','text_key':'b','level':3})
        self.assertIn('A11Y006', rule_ids([h1,h3]))
    def test_heading_sequence_ok(self):
        h1=node('Heading',{'text':'A','text_key':'a','level':1}); h2=node('Heading',{'text':'B','text_key':'b','level':2})
        self.assertNotIn('A11Y006', rule_ids([h1,h2]))
    def test_tiny_font(self):
        self.assertIn('A11Y007', rule_ids([text(style={'font_size':9})]))
    def test_readable_font_ok(self):
        self.assertNotIn('A11Y007', rule_ids([text(style={'font_size':14})]))
    def test_color_only_status(self):
        self.assertIn('A11Y008', rule_ids([node('Badge',{'status':'error'})]))
    def test_status_with_text_ok(self):
        self.assertNotIn('A11Y008', rule_ids([node('Badge',{'status':'error','status_text':'Failed'})]))
    def test_missing_role_info(self):
        b=button(); del b['props']['role']
        self.assertIn('A11Y009', rule_ids([b]))
    def test_role_present_ok(self):
        self.assertNotIn('A11Y009', rule_ids([button()]))

class LayoutTests(unittest.TestCase):
    def test_too_deep(self):
        cfg=Config(); cfg.max_depth=3
        deep=node('Card',children=[node('Card',children=[node('Card',children=[text()])])])
        self.assertIn('LAYOUT001', rule_ids([deep], cfg))
    def test_depth_ok(self):
        self.assertNotIn('LAYOUT001', rule_ids([node('Card',children=[text()])]))
    def test_too_broad(self):
        cfg=Config(); cfg.max_breadth=2
        self.assertIn('LAYOUT002', rule_ids([text(),text(),text()], cfg))
    def test_breadth_ok(self):
        self.assertNotIn('LAYOUT002', rule_ids([text(),text()]))
    def test_too_many_nodes(self):
        cfg=Config(); cfg.max_nodes=3
        self.assertIn('LAYOUT003', rule_ids([text(),text(),text()], cfg))
    def test_node_budget_ok(self):
        self.assertNotIn('LAYOUT003', rule_ids([text()]))
    def test_overflow_risk(self):
        self.assertIn('LAYOUT004', rule_ids([text('x'*200, style={'width':80})]))
    def test_long_text_wrapping_ok(self):
        self.assertNotIn('LAYOUT004', rule_ids([text('x'*200)]))
    def test_negative_width(self):
        self.assertIn('LAYOUT005', rule_ids([node('Card',{'style':{'width':-5}},children=[text()])]))
    def test_zero_height(self):
        self.assertIn('LAYOUT005', rule_ids([node('Card',{'style':{'height':0}},children=[text()])]))
    def test_string_width(self):
        self.assertIn('LAYOUT005', rule_ids([node('Card',{'style':{'width':'wide'}},children=[text()])]))
    def test_absolute_position(self):
        self.assertIn('LAYOUT006', rule_ids([text(style={'position':'absolute'})]))
    def test_flow_layout_ok(self):
        self.assertNotIn('LAYOUT006', rule_ids([text()]))


if __name__ == "__main__":
    unittest.main()
