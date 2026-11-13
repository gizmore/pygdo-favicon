from gdo.base.Application import Application
from gdo.base.Logger import Logger
from gdo.base.Util import Strings, Files
from gdo.core.GDO_File import GDO_File
from gdo.favicon.ImageConverter import ImageConverter
from gdo.file.GDO_SeoFile import GDO_SeoFile


class IcoGenerator:

    @classmethod
    def generate(cls, src_file: GDO_File):
        path = src_file.get_path()

        base = Application.config('dir.assets')

        cls._generate_b(path, f'{base}favicon32.png', 'PNG', (32, 32))
        cls._generate_b(path, f'{base}favicon180.png', 'PNG', (180, 180))
        cls._generate_b(path, f'{base}favicon192.png', 'PNG', (192, 192))
        cls._generate_b(path, f'{base}favicon512.png', 'PNG', (512, 512))
        cls._generate_b(path, f'{base}favicon.ico', 'ICO', (32, 32))

    @classmethod
    def _generate_b(cls, src_path: str, dest_path: str, to_fmt: str, dim: tuple[int, int]):
        new_path = ''
        try:
            seo_file = GDO_SeoFile.get_by_url(dest_path) or GDO_SeoFile.blank({'sf_url': dest_path})
            new_path = ImageConverter.convert(src_path, Application.temp_path(dest_path), to_fmt, dim)
            gdo_file = GDO_File.blank({
                'file_name': Strings.rsubstr_from(new_path, '/', new_path),
                'file_size': str(Files.size(new_path)),
                'file_mime': Files.mime(new_path),
                'file_hash': Files.md5(new_path),
                'file_width': str(dim[0]),
                'file_height': str(dim[1]),
            }).temp_path(new_path).no_delete(False).insert()
            # Files.move(new_path, gdo_file.get_path())
            seo_file.set_val('sf_file', gdo_file.get_id())
            seo_file.save()
        except Exception as e:
            Logger.exception(e, 'cannot convert image')
        finally:
            if new_path and Files.is_file(new_path):
                Files.remove(new_path)
