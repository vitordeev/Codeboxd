"""Seletor de imagem pensado para celular: botões "Tirar foto" e "Galeria".

Não há área de arrastar e soltar. O `rx.upload` continua por baixo (mesmo fluxo
de envio do Reflex), mas fica invisível: cada botão ajusta o atributo `capture`
do campo de arquivo e o abre. No celular, "Tirar foto" abre a câmera traseira;
no computador, os dois botões abrem o seletor de arquivos.

Uso: `image_picker('meu_upload', State.handler, disabled=..., compact=True)`,
em que `State.handler(files: list[rx.UploadFile])` recebe a foto escolhida.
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


def image_picker(upload_id: str, on_select, *, disabled=False, compact: bool = False) -> rx.Component:
    """Dois botões (câmera e galeria) ligados a um `rx.upload` oculto com o mesmo id."""
    hidden_upload = rx.upload(
        id=upload_id, accept=IMAGE_ACCEPT, max_files=1, max_size=MAX_IMAGE_BYTES, multiple=False,
        no_drag=True, no_click=True, no_keyboard=True, disabled=disabled,
        on_drop=on_select(rx.upload_files(upload_id=upload_id)),
        class_name='image-picker-input')
    return rx.el.div(
        hidden_upload,
        _button('Tirar foto', 'Tirar foto', 'camera', _open_script(upload_id, True), disabled, compact),
        _button('Galeria', 'Escolher da galeria', 'image', _open_script(upload_id, False), disabled, compact),
        id=f'{upload_id}-picker', role='group', aria_label='Anexar foto',
        class_name='image-picker compact' if compact else 'image-picker')
