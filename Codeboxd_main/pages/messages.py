"""Páginas de mensagens privadas: caixa de entrada e conversa individual."""
import reflex as rx

from ..components.image_picker import image_picker
from ..services.messages import MAX_BODY_CHARS
from ..state.messages import MESSAGE_IMAGE_UPLOAD, MessagesState as M
from ..state.social import SocialState as S
from .login import robo
from .social import BUTTON, INPUT, avatar, block_confirm_dialog, profile_actions, shell


def _login_prompt():
    return rx.el.div(
        rx.el.p('Entre na sua conta para ver suas mensagens.', class_name='text-gray-300'),
        rx.el.a('Entrar', href='/login', class_name=BUTTON),
        class_name='message-empty')


def _inbox_row(c):
    active = M.router.url.path == '/mensagens/' + c['id']
    return rx.el.li(
        rx.el.a(
            avatar(c['other_avatar_url'], c['other_display_name']),
            rx.el.div(
                rx.el.div(
                    rx.el.strong(c['other_display_name'], class_name='message-inbox-name'),
                    rx.el.time(c['time_label'], class_name='message-inbox-time'),
                    class_name='message-inbox-head'),
                rx.el.p(c['last_message_preview'], class_name='message-inbox-preview'),
                class_name='message-inbox-copy'),
            href='/mensagens/' + c['id'],
            class_name=rx.cond(active, 'message-inbox-link active', 'message-inbox-link'),
            aria_current=rx.cond(active, 'page', 'false'),
            aria_label='Abrir conversa com ' + c['other_display_name']),
        class_name='message-inbox-item', key=c['id'])


def _inbox_panel():
    """Lista de conversas: coluna esquerda no computador, tela própria no celular."""
    content = rx.cond(
        M.inbox_loading & ~M.inbox_loaded,
        rx.el.p('Carregando conversas…', role='status', class_name='message-sidebar-note'),
        rx.cond(
            (M.inbox_error != '') & (M.inbox.length() == 0),
            rx.el.div(
                rx.el.p(M.inbox_error, role='alert', class_name='text-red-400'),
                rx.el.button('Tentar novamente', type='button', on_click=M.load_inbox, class_name=BUTTON),
                class_name='message-sidebar-note'),
            rx.cond(
                M.inbox.length() > 0,
                rx.el.div(
                    rx.el.ul(rx.foreach(M.inbox, _inbox_row), class_name='message-inbox',
                             aria_label='Conversas'),
                    rx.cond(M.inbox_error != '', rx.el.p(M.inbox_error, role='alert', class_name='text-red-400')),
                    rx.cond(M.inbox_next_page > 0,
                            rx.el.button(rx.cond(M.inbox_more_loading, 'Carregando…', 'Carregar mais conversas'),
                                         type='button', on_click=M.load_more_inbox,
                                         disabled=M.inbox_more_loading, class_name='quiet-button message-more-button')),
                    class_name='message-sidebar-scroll'),
                rx.el.div(
                    robo('mensagens', classe='empty-robo empty-robo-sm'),
                    rx.el.p('Você ainda não tem conversas.', class_name='text-gray-300'),
                    rx.el.p('Abra o perfil de qualquer membro e use "Enviar mensagem".',
                            class_name='text-sm text-gray-400'),
                    class_name='message-sidebar-note'))))
    return rx.el.aside(
        rx.el.div(rx.el.h2('Conversas', class_name='message-sidebar-title'), class_name='message-sidebar-header'),
        content, class_name='message-sidebar', aria_label='Suas conversas')


def _app(kind, pane):
    return rx.el.div(_inbox_panel(), pane, class_name='message-app ' + kind)


def inbox_page():
    placeholder = rx.el.section(
        rx.el.div(
            rx.icon('message-circle', size=44),
            rx.el.p('Selecione uma conversa para começar.', class_name='message-placeholder-title'),
            rx.el.p('As mensagens são visíveis só para vocês dois.', class_name='message-placeholder-copy'),
            class_name='message-placeholder'),
        class_name='message-pane')
    return shell('Mensagens', 'Conversas privadas com outros membros.',
                 rx.cond(M.is_authenticated, _app('is-inbox', placeholder), _login_prompt()))


def _message_row(m):
    mine = m['mine'] == 'true'
    return rx.el.li(
        rx.el.div(
            rx.el.span(rx.cond(mine, 'Você: ', M.conversation['other_display_name'] + ': '), class_name='sr-only'),
            # Foto no balão; clicar abre em tamanho real em outra aba.
            rx.cond(m['image_url'] != '', rx.el.a(
                rx.el.img(src=m['image_url'], alt=rx.cond(m['body'] != '', 'Foto: ' + m['body'], 'Foto enviada na conversa'),
                          loading='lazy', decoding='async', class_name='message-image',
                          style={'aspectRatio': rx.cond(m['image_ratio'] != '', m['image_ratio'], 'auto')}),
                href=m['image_url'], target='_blank', rel='noopener noreferrer',
                class_name='message-image-link', aria_label='Abrir foto em tamanho real')),
            rx.cond(m['body'] != '', rx.el.p(m['body'], class_name='message-body')),
            rx.el.div(
                rx.cond(~mine, rx.el.button('Denunciar', type='button', on_click=M.open_message_report(m['id']),
                                            class_name='message-report-button',
                                            aria_label='Denunciar esta mensagem')),
                rx.el.time(m['hour_label'], title=m['time_label'], class_name='message-time'),
                class_name='message-meta'),
            class_name=rx.cond(m['image_url'] != '', 'message-bubble has-image', 'message-bubble')),
        class_name=rx.cond(mine, 'message-row mine', 'message-row theirs'), key=m['id'])


def _message_report_dialog():
    return rx.cond(M.message_report_id != '', rx.el.div(
        rx.el.section(
            rx.el.h2('Denunciar mensagem', class_name='text-xl font-bold'),
            rx.el.p('A moderação verá só esta mensagem e até 5 anteriores. A conversa não é alterada.',
                    class_name='text-sm text-gray-400'),
            rx.el.form(
                rx.cond(M.message_report_error != '',
                        rx.el.p(M.message_report_error, role='alert', class_name='text-sm text-red-400')),
                rx.el.label('Motivo', html_for='message-report-reason', class_name='block text-sm text-gray-300'),
                rx.el.select(rx.el.option('Spam', value='spam'), rx.el.option('Assédio', value='harassment'),
                             rx.el.option('Conteúdo impróprio', value='inappropriate'), rx.el.option('Outro', value='other'),
                             id='message-report-reason', name='reason', value=M.message_report_reason,
                             on_change=M.set_message_report_reason, class_name=INPUT),
                rx.el.label('Detalhes (obrigatórios)', html_for='message-report-description',
                            class_name='block text-sm text-gray-300'),
                rx.el.textarea(id='message-report-description', name='description', required=True, min_length=1,
                               max_length=2000, value=M.message_report_description,
                               on_change=M.set_message_report_description, class_name=INPUT),
                rx.el.div(
                    rx.el.button('Cancelar', type='button', on_click=M.close_message_report,
                                 disabled=M.message_report_sending, class_name='quiet-button'),
                    rx.el.button(rx.cond(M.message_report_sending, 'Enviando…', 'Enviar denúncia'), type='submit',
                                 disabled=M.message_report_sending, class_name=BUTTON),
                    class_name='flex justify-end gap-3'),
                on_submit=M.submit_message_report, class_name='space-y-3'),
            class_name='report-dialog-card', role='dialog', aria_modal='true', aria_label='Denunciar mensagem'),
        class_name='report-dialog-overlay'), rx.fragment())


def _attach_buttons():
    """Câmera e galeria à esquerda do campo; só aparecem com a hospedagem de fotos ligada."""
    return rx.cond(M.images_enabled, image_picker(MESSAGE_IMAGE_UPLOAD, M.stage_message_image,
                                                  disabled=M.sending | ~M.can_send, compact=True),
                   rx.fragment())


def _attachment_chip():
    return rx.cond(M.has_attachment, rx.el.div(
        rx.icon('image', size=18, class_name='message-attachment-icon'),
        rx.el.div(
            rx.el.span(M.message_image_name, class_name='message-attachment-name'),
            rx.el.span(M.message_image_size + ' · será enviada com a mensagem', class_name='message-attachment-size'),
            class_name='message-attachment-copy'),
        rx.el.button(rx.icon('x', size=16), type='button', on_click=M.remove_message_image,
                     disabled=M.sending, class_name='message-attachment-remove', aria_label='Remover foto'),
        class_name='message-attachment', role='status'))


def _composer():
    return rx.el.form(
        _attachment_chip(),
        rx.el.div(
            _attach_buttons(),
            rx.el.label('Escreva uma mensagem', html_for='message-composer', class_name='sr-only'),
            rx.el.textarea(id='message-composer', name='body', value=M.draft, on_change=M.set_draft,
                           max_length=MAX_BODY_CHARS, rows=1, enter_key_submit=True,
                           placeholder=rx.cond(M.has_attachment, 'Legenda (opcional)', 'Mensagem'),
                           disabled=M.sending | ~M.can_send,
                           aria_describedby='message-composer-help', class_name='message-composer-input'),
            rx.el.button(rx.cond(M.sending, rx.icon('loader-circle', size=20, class_name='message-spin'),
                                 rx.icon('send-horizontal', size=20)),
                         type='submit', disabled=M.sending | ~M.can_send, class_name='message-send-button',
                         aria_label=rx.cond(M.sending, 'Enviando mensagem', 'Enviar mensagem')),
            class_name='message-composer-bar'),
        rx.el.div(
            rx.el.p('Enter envia · Shift+Enter quebra a linha', id='message-composer-help',
                    class_name='message-composer-help'),
            rx.cond(M.show_counter,
                    rx.el.span(M.draft_length.to_string() + f'/{MAX_BODY_CHARS}', class_name='message-counter',
                               aria_live='polite')),
            class_name='message-composer-foot'),
        rx.cond(M.send_error != '', rx.el.p(M.send_error, role='alert', class_name='message-send-error')),
        rx.cond((M.send_error == '') & (M.send_status != ''),
                rx.el.p(M.send_status, role='status', class_name='sr-only')),
        on_submit=M.send, class_name='message-composer', aria_label='Enviar mensagem')


def conversation_page():
    header = rx.el.header(
        rx.el.a(rx.icon('arrow-left', size=20), href='/mensagens', class_name='message-back-link',
                aria_label='Voltar para as conversas'),
        # Foto com o menu de ações (Seguir, Mensagem, Bloquear); o nome leva ao perfil.
        rx.cond(M.conversation['id'] != '', profile_actions(
            rx.cond(M.conversation['other_status'] == 'disabled', '', M.conversation['other_user_id']),
            M.conversation['other_display_name'],
            avatar(M.conversation['other_avatar_url'], M.conversation['other_display_name']), 'thread',
            avatar(M.conversation['other_avatar_url'], M.conversation['other_display_name']))),
        rx.cond(M.conversation['id'] != '', rx.el.a(
            rx.el.div(
                rx.el.h2(M.conversation['other_display_name'], class_name='message-thread-name'),
                rx.cond(M.conversation['other_username'] != '',
                        rx.el.span('@' + M.conversation['other_username'], class_name='message-thread-username')),
                class_name='message-thread-copy'),
            href='/perfil/' + M.conversation['other_user_id'], class_name='message-thread-identity',
            aria_label='Ver perfil de ' + M.conversation['other_display_name'])),
        rx.el.button(rx.icon('refresh-cw', size=18, class_name=rx.cond(M.history_loading, 'message-spin', '')),
                     type='button', on_click=M.refresh_conversation, disabled=M.history_loading,
                     class_name='message-icon-button', aria_label='Atualizar conversa', title='Atualizar conversa'),
        class_name='message-thread-header')
    history = rx.el.div(
        rx.cond(M.history_has_more, rx.el.button(
            rx.cond(M.older_loading, 'Carregando…', 'Carregar mensagens anteriores'), type='button',
            on_click=M.load_older, disabled=M.older_loading, class_name='message-older-button')),
        rx.cond(M.older_error != '', rx.el.p(M.older_error, role='alert', class_name='message-send-error')),
        rx.cond(M.history_loading & (M.messages.length() == 0),
                rx.el.p('Carregando conversa…', role='status', class_name='message-system-note')),
        rx.cond(M.messages.length() > 0,
                rx.el.ol(rx.foreach(M.messages, _message_row), class_name='message-list'),
                rx.cond(~M.history_loading & (M.history_error == ''),
                        rx.el.p('Nenhuma mensagem ainda. Diga olá!', class_name='message-system-note'))),
        id='message-history', class_name='message-history', role='log', aria_live='polite',
        aria_label='Histórico da conversa', tab_index=0)
    pane = rx.el.section(
        header,
        rx.cond(M.message_report_notice != '',
                rx.el.p(M.message_report_notice, role='status', class_name='message-notice')),
        rx.cond(M.history_error != '', rx.el.div(
            rx.el.p(M.history_error, role='alert', class_name='text-red-400'),
            rx.el.button('Tentar novamente', type='button', on_click=M.refresh_conversation, class_name=BUTTON),
            class_name='message-placeholder')),
        rx.cond(M.conversation['id'] != '', rx.fragment(
            history,
            rx.cond(S.blocked_ids.contains(M.conversation['other_user_id']),
                    rx.el.div(rx.el.p('Você bloqueou este membro. Desbloqueie para voltar a conversar.'),
                              rx.el.button('Desbloquear', type='button', class_name='quiet-button',
                                           on_click=S.ask_block(M.conversation['other_user_id'],
                                                                M.conversation['other_display_name'])),
                              role='status', class_name='message-notice message-block-notice'),
                    rx.cond(M.blocked_notice != '',
                            rx.el.p(M.blocked_notice, role='status', class_name='message-notice'))),
            _composer())),
        class_name='message-pane message-thread')
    return rx.fragment(
        shell('Mensagens', 'Conversas privadas com outros membros.',
              rx.cond(M.is_authenticated, _app('is-thread', pane), _login_prompt())),
        _message_report_dialog(), block_confirm_dialog())
