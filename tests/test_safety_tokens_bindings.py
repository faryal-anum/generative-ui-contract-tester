import unittest
from helpers import button, node, rule_ids, text, token_config
from generative_ui_contract_tester import Config


class ActionTests(unittest.TestCase):
    def test_javascript_url(self):
        b=button(label='Go'); b['action']={'type':'open_url','url':'javascript:alert(1)'}
        self.assertIn('ACTION001', rule_ids([b]))
    def test_data_url(self):
        b=button(label='Go'); b['action']={'type':'open_url','url':'data:text/html;base64,x'}
        self.assertIn('ACTION002', rule_ids([b]))
    def test_vbscript_url(self):
        b=button(label='Go'); b['action']={'type':'open_url','url':'vbscript:msgbox'}
        self.assertIn('ACTION002', rule_ids([b]))
    def test_external_domain_blocked(self):
        b=button(label='Go'); b['action']={'type':'open_url','url':'https://evil.example/x'}
        self.assertIn('ACTION003', rule_ids([b], token_config()))
    def test_allowlisted_domain_ok(self):
        b=button(label='Go'); b['action']={'type':'open_url','url':'https://example.com/help'}
        self.assertNotIn('ACTION003', rule_ids([b], token_config()))
    def test_subdomain_of_allowlisted_ok(self):
        b=button(label='Go'); b['action']={'type':'open_url','url':'https://app.example.com/help'}
        self.assertNotIn('ACTION003', rule_ids([b], token_config()))
    def test_lookalike_domain_blocked(self):
        b=button(label='Go'); b['action']={'type':'open_url','url':'https://notexample.com/help'}
        self.assertIn('ACTION003', rule_ids([b], token_config()))
    def test_destructive_without_confirmation(self):
        b=button(label='Delete'); b['action']={'type':'delete'}
        self.assertIn('ACTION004', rule_ids([b]))
    def test_destructive_with_confirmation_ok(self):
        b=button(label='Delete'); b['action']={'type':'delete','requires_confirmation':True}
        self.assertNotIn('ACTION004', rule_ids([b]))
    def test_destructive_flag(self):
        b=button(label='Go'); b['action']={'type':'custom','destructive':True}
        self.assertIn('ACTION004', rule_ids([b]))
    def test_action_without_type(self):
        b=button(label='Go'); b['action']={'target':'/x'}
        self.assertIn('ACTION005', rule_ids([b]))
    def test_navigate_without_target(self):
        b=button(label='Go'); b['action']={'type':'navigate'}
        self.assertIn('ACTION005', rule_ids([b]))
    def test_navigate_with_target_ok(self):
        b=button(label='Go'); b['action']={'type':'navigate','target':'/home'}
        self.assertNotIn('ACTION005', rule_ids([b]))
    def test_unknown_action_type(self):
        b=button(label='Go'); b['action']={'type':'teleport','target':'/x'}
        self.assertIn('ACTION006', rule_ids([b]))
    def test_http_link_warns(self):
        self.assertIn('ACTION007', rule_ids([node('Link',{'label':'Old','role':'link','href':'http://example.com'})], token_config()))
    def test_https_link_ok(self):
        self.assertNotIn('ACTION007', rule_ids([node('Link',{'label':'Help','role':'link','href':'https://example.com'})], token_config()))
    def test_pay_without_confirmation(self):
        b=button(label='Pay'); b['action']={'type':'pay'}
        self.assertIn('ACTION008', rule_ids([b]))
    def test_pay_with_confirmation_ok(self):
        b=button(label='Pay'); b['action']={'type':'pay','requires_confirmation':True}
        self.assertNotIn('ACTION008', rule_ids([b]))
    def test_action_not_object(self):
        b=button(); b['action']='delete'
        self.assertIn('ACTION005', rule_ids([b]))

class TokenTests(unittest.TestCase):
    def test_off_token_color(self):
        self.assertIn('TOKEN001', rule_ids([text(style={'color':'#ff00ff'})], token_config()))
    def test_token_color_ok(self):
        self.assertNotIn('TOKEN001', rule_ids([text(style={'color':'#0f172a','background':'#ffffff'})], token_config()))
    def test_short_hex_token_color_ok(self):
        cfg=Config(); cfg.apply_tokens({'colors':['#ffffff']})
        self.assertNotIn('TOKEN001', rule_ids([text(style={'color':'#fff'})], cfg))
    def test_off_scale_padding(self):
        self.assertIn('TOKEN002', rule_ids([text(style={'padding':7})], token_config()))
    def test_on_scale_padding_ok(self):
        self.assertNotIn('TOKEN002', rule_ids([text(style={'padding':16})], token_config()))
    def test_off_scale_radius(self):
        self.assertIn('TOKEN003', rule_ids([text(style={'border_radius':3})], token_config()))
    def test_on_scale_radius_ok(self):
        self.assertNotIn('TOKEN003', rule_ids([text(style={'border_radius':12})], token_config()))
    def test_off_scale_font_size(self):
        self.assertIn('TOKEN004', rule_ids([text(style={'font_size':15})], token_config()))
    def test_on_scale_font_size_ok(self):
        self.assertNotIn('TOKEN004', rule_ids([text(style={'font_size':16})], token_config()))
    def test_unknown_font_family(self):
        self.assertIn('TOKEN005', rule_ids([text(style={'font_family':'Comic Sans'})], token_config()))
    def test_token_font_family_ok(self):
        self.assertNotIn('TOKEN005', rule_ids([text(style={'font_family':'Inter'})], token_config()))
    def test_no_tokens_no_token_rules(self):
        self.assertNotIn('TOKEN001', rule_ids([text(style={'color':'#ff00ff','padding':7})]))

class BindingTests(unittest.TestCase):
    def test_undeclared_state(self):
        self.assertIn('BIND001', rule_ids([node('Text',{'text':'x','text_key':'k'},binding='account.balance')]))
    def test_declared_state_ok(self):
        self.assertNotIn('BIND001', rule_ids([node('Text',{'text':'x','text_key':'k'},binding='user.name')]))
    def test_nested_declared_ok(self):
        self.assertNotIn('BIND001', rule_ids([node('Text',{'text':'x','text_key':'k'},binding='user.profile.name')]))
    def test_indexed_binding_ok(self):
        self.assertNotIn('BIND001', rule_ids([node('Text',{'text':'x','text_key':'k'},binding='user.items[0]')], state={'user':{}}))
    def test_raw_html_in_text(self):
        self.assertIn('BIND002', rule_ids([text('<b>Bold</b> claim')]))
    def test_plain_text_ok(self):
        self.assertNotIn('BIND002', rule_ids([text('A plain claim')]))
    def test_script_in_text(self):
        self.assertIn('BIND003', rule_ids([text('run eval(payload) now')]))
    def test_script_in_binding(self):
        self.assertIn('BIND003', rule_ids([node('Text',{'text':'x','text_key':'k'},binding='eval(user)')]))
    def test_expression_binding(self):
        self.assertIn('BIND004', rule_ids([node('Text',{'text':'x','text_key':'k'},binding='user.name + user.id')]))
    def test_sensitive_binding_unmasked(self):
        self.assertIn('BIND005', rule_ids([node('Text',{'text':'x','text_key':'k'},binding='user.password')]))
    def test_sensitive_binding_masked_ok(self):
        self.assertNotIn('BIND005', rule_ids([node('Text',{'text':'x','text_key':'k','masked':True},binding='user.password')]))
    def test_token_binding_unmasked(self):
        self.assertIn('BIND005', rule_ids([node('Text',{'text':'x','text_key':'k'},binding='user.api_token')]))

class I18nContentSecurityTests(unittest.TestCase):
    def test_long_hardcoded_string(self):
        self.assertIn('I18N001', rule_ids([node('Text',{'text':'x'*80})]))
    def test_long_string_with_key_ok(self):
        self.assertNotIn('I18N001', rule_ids([text('x'*80)]))
    def test_require_i18n_keys(self):
        cfg=Config(); cfg.require_i18n_keys=True
        self.assertIn('I18N002', rule_ids([node('Text',{'text':'Hi'})], cfg))
    def test_i18n_not_required_by_default(self):
        self.assertNotIn('I18N002', rule_ids([node('Text',{'text':'Hi'})]))
    def test_hardcoded_currency(self):
        self.assertIn('I18N003', rule_ids([text('Total $1,250.00 due')]))
    def test_hardcoded_date(self):
        self.assertIn('I18N003', rule_ids([text('Due 12/31/2026 soon')]))
    def test_physical_alignment(self):
        self.assertIn('I18N004', rule_ids([text(align='left')]))
    def test_logical_alignment_ok(self):
        self.assertNotIn('I18N004', rule_ids([text(align='start')]))
    def test_placeholder_text(self):
        self.assertIn('CONTENT001', rule_ids([text('Lorem ipsum dolor')]))
    def test_todo_text(self):
        self.assertIn('CONTENT001', rule_ids([text('TODO write copy')]))
    def test_empty_text(self):
        self.assertIn('CONTENT002', rule_ids([node('Text',{'text':'  '})]))
    def test_bound_text_not_empty(self):
        self.assertNotIn('CONTENT002', rule_ids([node('Text',{},binding='user.name')]))
    def test_shouting_text(self):
        self.assertIn('CONTENT003', rule_ids([text('THIS HEADING SHOUTS AT EVERY READER')]))
    def test_sentence_case_ok(self):
        self.assertNotIn('CONTENT003', rule_ids([text('This heading reads calmly for readers')]))
    def test_inline_handler(self):
        self.assertIn('SEC001', rule_ids([button(onClick='steal()')]))
    def test_typed_action_ok(self):
        self.assertNotIn('SEC001', rule_ids([button()]))
    def test_webview_external(self):
        self.assertIn('SEC002', rule_ids([node('WebView',{'url':'https://ads.other.example/'})], token_config()))
    def test_webview_allowlisted_ok(self):
        self.assertNotIn('SEC002', rule_ids([node('WebView',{'url':'https://example.com/embed'})], token_config()))
    def test_password_field_unmasked(self):
        self.assertIn('SEC003', rule_ids([node('TextField',{'label':'Password','role':'textbox','input_type':'text'})]))
    def test_password_field_masked_ok(self):
        self.assertNotIn('SEC003', rule_ids([node('TextField',{'label':'Password','role':'textbox','input_type':'password'})]))
    def test_external_image_domain(self):
        self.assertIn('SEC004', rule_ids([node('Image',{'src':'https://cdn.other.example/a.png','alt':'Chart'})], token_config()))
    def test_allowlisted_image_ok(self):
        self.assertNotIn('SEC004', rule_ids([node('Image',{'src':'https://example.com/a.png','alt':'Chart'})], token_config()))
    def test_relative_image_ok(self):
        self.assertNotIn('SEC004', rule_ids([node('Image',{'src':'/a.png','alt':'Chart'})], token_config()))


if __name__ == "__main__":
    unittest.main()
