"""Troca das áreas de arrastar por câmera e galeria (trocar-upload-por-camera-galeria, 18/12/2026).

Perfil (banner e foto), imagem do post e capa manual do admin (cadastro e
edição) usam `image_picker` com o mesmo `upload_id` de antes. Só renderiza os
componentes; nenhum serviço real é chamado.
"""
from pathlib import Path
import unittest

from Codeboxd_main.components.image_picker import IMAGE_ACCEPT, MAX_IMAGE_BYTES, image_picker
from Codeboxd_main.pages.admin import admin_catalog_page
from Codeboxd_main.pages.social import post_image_picker, profile_page
from Codeboxd_main.state.social import SocialState

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / 'Codeboxd_main' / 'pages'
DROPZONE_TEXT = ('arrastar', 'arraste', 'Escolher ou arrastar', 'Selecionar capa', 'Selecionar nova capa',
                 'profile-upload-dropzone', 'post-image-dropzone')
SCREENS = {
    'social.py': ('profile_banner_upload', 'profile_avatar_upload', 'post_image_upload'),
    'admin.py': ('catalog_cover_create_upload', 'catalog_cover_edit_upload'),
}


def source(name):
    return (PAGES / name).read_text(encoding='utf-8')


def rendered(component):
    return str(component.render()) if hasattr(component, 'render') else str(component)


class SourceTests(unittest.TestCase):
    def test_pages_have_no_visible_dropzone(self):
        for name in SCREENS:
            text = source(name)
            self.assertNotIn('rx.upload(', text, name)
            for phrase in DROPZONE_TEXT:
                self.assertNotIn(phrase, text, f'{name}: {phrase}')

    def test_each_screen_uses_the_picker_with_its_original_upload_id(self):
        for name, ids in SCREENS.items():
            text = source(name)
            for upload_id in ids:
                self.assertRegex(text, rf'image_picker\([\'"]{upload_id}[\'"]', upload_id)

    def test_staging_buttons_still_read_the_same_uploads(self):
        social, admin = source('social.py'), source('admin.py')
        # Desde 18/12 (corrigir-testes-colaborador-deploy) o perfil prepara a foto ao escolher.
        self.assertIn("image_picker('profile_banner_upload',S.stage_profile_banner,", social)
        self.assertIn("image_picker('profile_avatar_upload',S.stage_profile_avatar,", social)
        self.assertNotIn('Preparar foto', social)
        self.assertNotIn('Preparar banner', social)
        self.assertIn("image_picker('post_image_upload',S.stage_post_image)", social)
        for mode in ('create', 'edit'):
            self.assertIn(f'rx.upload_files(upload_id="catalog_cover_{mode}_upload"), "{mode}")', admin)

    def test_picker_keeps_types_and_size_limit(self):
        self.assertEqual(MAX_IMAGE_BYTES, 5 * 1024 * 1024)
        self.assertEqual(IMAGE_ACCEPT, {'image/png': ['.png'], 'image/jpeg': ['.jpg', '.jpeg'],
                                        'image/webp': ['.webp'], 'image/gif': ['.gif']})


class RenderTests(unittest.TestCase):
    def test_profile_page_renders_camera_and_gallery_for_banner_and_photo(self):
        page = rendered(profile_page())
        for upload_id in ('profile_banner_upload', 'profile_avatar_upload'):
            self.assertIn(f'#{upload_id}-picker input[type=file]', page)
        # A foto é preparada ao escolher (corrigir-testes-colaborador-deploy).
        self.assertNotIn('Preparar foto', page)
        self.assertIn('"aria-label":"Tirar foto"', page)
        self.assertIn('"aria-label":"Escolher da galeria"', page)
        self.assertNotIn('arrast', page.lower())

    def test_post_picker_still_stages_on_selection(self):
        page = rendered(post_image_picker())
        self.assertIn('#post_image_upload-picker input[type=file]', page)
        self.assertIn('Descartar', page)
        self.assertNotIn('arrast', page.lower())

    def test_admin_catalog_renders_pickers_for_create_and_edit(self):
        page = rendered(admin_catalog_page('movie'))
        for mode in ('create', 'edit'):
            self.assertIn(f'#catalog_cover_{mode}_upload-picker input[type=file]', page)
        self.assertIn('"Capa"', page)  # carregamento-fotos-perfil: rótulo sem citar o provedor
        self.assertIn('"Nova capa"', page)
        self.assertNotIn('Cloudinary', page)
        self.assertNotIn('Selecionar capa', page)

    def test_picker_without_handler_has_no_drop_staging(self):
        """Sem handler (admin), o seletor só guarda o arquivo para o envio do formulário."""
        field = image_picker('profile_avatar_upload', label='Foto de perfil', show_selected=True)
        dropzone = field.children[1].children[0].children[0]
        hooks = ' '.join(h for prop in dropzone.special_props for h in (prop._var_data.hooks if prop._var_data else ()))
        # Sem handler, o upload só guarda a seleção (lida depois pelo formulário).
        self.assertIn('updatedFilesById["profile_avatar_upload"] = e', hooks)
        self.assertNotIn('stage_', hooks)
        with_handler = post_image_picker().children[1].children[0].children[0]
        self.assertIn('stage_post_image', ' '.join(with_handler.special_props[0]._var_data.hooks))

    def test_compact_variant_is_unchanged(self):
        page = rendered(image_picker('message_image_upload', SocialState.stage_post_image, compact=True))
        self.assertIn('image-picker compact', page)
        self.assertNotIn('Arquivo escolhido', page)


if __name__ == '__main__':
    unittest.main()


class ProfileAutoStageTests(unittest.TestCase):
    """corrigir-testes-colaborador-deploy: escolher a foto já a prepara (sem "Preparar")."""

    def test_profile_pickers_stage_on_selection(self):
        from Codeboxd_main.state.social import SocialState
        for upload_id, handler, name in (('profile_avatar_upload', SocialState.stage_profile_avatar, 'stage_profile_avatar'),
                                         ('profile_banner_upload', SocialState.stage_profile_banner, 'stage_profile_banner')):
            field = image_picker(upload_id, handler, label='x')
            dropzone = field.children[1].children[0].children[0]
            hooks = ' '.join(h for prop in dropzone.special_props for h in (prop._var_data.hooks if prop._var_data else ()))
            self.assertIn(name, hooks)
