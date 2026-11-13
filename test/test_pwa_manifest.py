import json
import unittest
from unittest.mock import Mock, patch

from gdo.favicon.method.pwa_manifest import pwa_manifest
from gdo.favicon.module_favicon import module_favicon


class ManifestTest(unittest.TestCase):
    def setUp(self):
        self.module = Mock()
        self.module.cfg_offer_pwa.return_value = True
        self.module.cfg_favicon_original.return_value = object()
        self.module.cfg_bg_color.return_value = '#eeeeee'
        self.module.cfg_theme_color.return_value = '#111111'
        self.module.av_cache_key.return_value = 'rev1'

    def execute(self):
        with patch.object(module_favicon, 'instance', return_value=self.module), \
             patch('gdo.base.Method.Application.get_mode', return_value=None), \
             patch('gdo.favicon.method.pwa_manifest.Application.web_root', return_value='/app/'), \
             patch('gdo.favicon.method.pwa_manifest.Application.config', return_value='A "site"'), \
             patch('gdo.favicon.method.pwa_manifest.t', side_effect=lambda key: {'sitename': 'A "site"', 'sitedesc': 'Description'}[key]):
            return pwa_manifest().gdo_execute()

    def test_manifest_is_plain_json_with_escaped_names_and_subdirectory(self):
        result = self.execute()
        body = json.loads(result.body)
        self.assertEqual('A "site"', body['name'])
        self.assertEqual('/app/', body['start_url'])
        self.assertEqual('/app/assets/favicon192.png?rev1', body['icons'][0]['src'])
        self.assertNotIn('data', body)
        self.assertEqual('application/manifest+json; charset=UTF-8', result.content_type)

    def test_disabled_or_missing_icon_returns_404(self):
        for setting in ('cfg_offer_pwa', 'cfg_favicon_original'):
            with self.subTest(setting=setting):
                self.module.cfg_offer_pwa.return_value = True
                self.module.cfg_favicon_original.return_value = object()
                getattr(self.module, setting).return_value = False
                self.assertEqual('404 Not Found', self.execute().status)

    def test_manifest_link_is_opt_in(self):
        class Page:
            _meta = ''
            _link = ''
        with patch('gdo.favicon.module_favicon.Application.web_root', return_value='/app/'), \
             patch('gdo.favicon.module_favicon.module_favicon.av_cache_key', return_value='rev'), \
             patch('gdo.base.util.href.Application.get_lang_iso', return_value='en'):
            for enabled in (False, True):
                Page._link = ''
                self.module.cfg_offer_pwa.return_value = enabled
                module_favicon.gdo_load_scripts(self.module, Page())
                self.assertEqual(enabled, 'rel="manifest"' in Page._link)
                if enabled:
                    self.assertIn('/app/favicon.pwa_manifest.json', Page._link)
