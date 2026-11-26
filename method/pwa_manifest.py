from gdo.base.Application import Application
from gdo.base.GDT_RawResponse import GDT_RawResponse
from gdo.base.Method import Method
from gdo.base.Trans import t
from gdo.favicon.module_favicon import module_favicon


class pwa_manifest(Method):

    def gdo_method_hidden(self) -> bool:
        return True
    def gdo_execute(self):
        module = module_favicon.instance()
        if not module.cfg_offer_pwa() or not module.cfg_favicon_original():
            return GDT_RawResponse.json({'error': 'PWA not available'}, status='404 Not Found')
        root = Application.web_root().rstrip('/') + '/'
        revision = module.av_cache_key()
        manifest = {
            'name': t('sitename'),
            'short_name': Application.config('core.sitename'),
            'description': t('sitedesc'),
            'start_url': root,
            'scope': root,
            'display': 'standalone',
            'background_color': module.cfg_bg_color(),
            'theme_color': module.cfg_theme_color(),
            'icons': [
                {'src': f'{root}assets/favicon{size}.png?{revision}',
                 'sizes': f'{size}x{size}', 'type': 'image/png'}
                for size in (192, 512)
            ],
        }
        return GDT_RawResponse.json(manifest, 'application/manifest+json; charset=UTF-8')
