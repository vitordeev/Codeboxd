"""Seletor de imagem pensado para celular: botões "Tirar foto" e "Galeria".

Não há área de arrastar e soltar. O `rx.upload` continua por baixo (mesmo fluxo
de envio do Reflex), mas fica invisível: cada botão ajusta o atributo `capture`
do campo de arquivo e o abre. No celular, "Tirar foto" abre a câmera traseira;
no computador, os dois botões abrem o seletor de arquivos.

Uso: `image_picker('meu_upload', State.handler, disabled=..., compact=True)`,
em que `State.handler(files: list[rx.UploadFile])` recebe a foto escolhida.
Com `on_select=None` a foto só fica selecionada no `rx.upload` (mesmo id) e a
tela a prepara depois com `rx.upload_files(upload_id=...)`, como no perfil e no
admin. A versão normal (não compacta) mostra um rótulo opcional e o nome do
arquivo selecionado (`show_selected`).
"""
import json

import reflex as rx
from reflex.vars.function import FunctionStringVar

IMAGE_ACCEPT = {'image/png': ['.png'], 'image/jpeg': ['.jpg', '.jpeg'], 'image/webp': ['.webp'],
                'image/gif': ['.gif']}
MAX_IMAGE_BYTES = 5 * 1024 * 1024


def _open_script(upload_id: str, camera: bool) -> str:
    """Função JS que abre o campo de arquivo; com câmera, pede a câmera traseira.

    Roda direto no clique (sem passar pela fila de eventos), porque o iOS só
    abre o seletor de arquivos dentro do gesto do usuário.
    """
    selector = json.dumps(f'#{upload_id}-picker input[type=file]')
    toggle = ("i.setAttribute('capture', 'environment');" if camera
              else "i.removeAttribute('capture');")
    return f"(() => {{ const i = document.querySelector({selector}); if (!i) return; {toggle} i.click(); }})"


def _button(label: str, aria_label: str, icon: str, script: str, disabled, compact: bool):
    content = (rx.icon(icon, size=20),) if compact else (rx.icon(icon, size=18), rx.el.span(label))
    return rx.el.button(
        *content, type='button', on_click=FunctionStringVar.create(script), disabled=disabled,
        aria_label=aria_label, title=aria_label,
        class_name='image-picker-button compact' if compact else 'image-picker-button')


def image_picker(upload_id: str, on_select=None, *, disabled=False, compact: bool = False,
                 label: str = '', show_selected: bool = False, accept: dict | None = None,
                 max_size: int = MAX_IMAGE_BYTES, on_start=None) -> rx.Component:
    """Dois botões (câmera e galeria) ligados a um `rx.upload` oculto com o mesmo id."""
    upload_props = dict(
        id=upload_id, accept=accept or IMAGE_ACCEPT, max_files=1, max_size=max_size, multiple=False,
        no_drag=True, no_click=True, no_keyboard=True, disabled=disabled, class_name='image-picker-input')
    if on_select is not None:
        upload = on_select(rx.upload_files(upload_id=upload_id))
        # `on_start` liga um indicador de carregamento antes de o arquivo subir.
        upload_props['on_drop'] = [on_start, upload] if on_start is not None else upload
    buttons = rx.el.div(
        rx.upload(**upload_props),
        _button('Tirar foto', 'Tirar foto', 'camera', _open_script(upload_id, True), disabled, compact),
        _button('Galeria', 'Escolher da galeria', 'image', _open_script(upload_id, False), disabled, compact),
        id=f'{upload_id}-picker', role='group', aria_label=label or 'Anexar foto',
        class_name='image-picker compact' if compact else 'image-picker')
    if compact or not (label or show_selected):
        return buttons
    selected = rx.selected_files(upload_id)
    return rx.el.div(
        rx.el.span(label, class_name='image-picker-label') if label else rx.fragment(),
        buttons,
        rx.cond(selected.length() > 0,
                rx.el.p('Arquivo escolhido: ', selected[0], class_name='image-picker-selected'),
                rx.fragment()) if show_selected else rx.fragment(),
        class_name='image-picker-field')
