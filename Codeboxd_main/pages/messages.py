"""Páginas de mensagens privadas: caixa de entrada e conversa individual."""
import reflex as rx

from ..services.messages import MAX_BODY_CHARS
from ..state.messages import MessagesState as M
from .social import BUTTON, INPUT, avatar, shell


def _login_prompt():
    return rx.el.div(
        rx.el.p('Entre na sua conta para ver suas mensagens.', class_name='text-gray-300'),
        rx.el.a('Entrar', href='/login', class_name=BUTTON),
        class_name='message-empty')


def _inbox_row(c):
    return rx.el.li(
        rx.el.a(
            avatar(c['other_avatar_url'], c['other_display_name']),
            rx.el.div(
                rx.el.div(
                    rx.el.strong(c['other_display_name'], class_name='message-inbox-name'),
                    rx.el.time(c['time_label'], class_name='message-inbox-time'),
                    class_name='message-inbox-head'),
                rx.cond(c['other_username'] != '',
                        rx.el.span('@' + c['other_username'], class_name='message-inbox-username')),
                rx.el.p(c['last_message_preview'], class_name='message-inbox-preview'),
                class_name='message-inbox-copy'),
            href='/mensagens/' + c['id'], class_name='message-inbox-link',
            aria_label='Abrir conversa com ' + c['other_display_name']),
        class_name='message-inbox-item', key=c['id'])


def inbox_page():
    content = rx.cond(
        M.inbox_loading & ~M.inbox_loaded,
        rx.el.p('Carregando conversas…', role='status', class_name='text-amber-300'),
        rx.cond(
            (M.inbox_error != '') & (M.inbox.length() == 0),
            rx.el.div(
                rx.el.p(M.inbox_error, role='alert', class_name='text-red-400'),
                rx.el.button('Tentar novamente', type='button', on_click=M.load_inbox, class_name=BUTTON),
                class_name='message-empty'),
            rx.cond(
                M.inbox.length() > 0,
                rx.el.div(
                    rx.el.ul(rx.foreach(M.inbox, _inbox_row), class_name='message-inbox',
                             aria_label='Conversas'),
                    rx.cond(M.inbox_error != '', rx.el.p(M.inbox_error, role='alert', class_name='text-red-400')),
                    rx.cond(M.inbox_next_page > 0,
                            rx.el.button(rx.cond(M.inbox_more_loading, 'Carregando…', 'Carregar mais conversas'),
                                         type='button', on_click=M.load_more_inbox,
                                         disabled=M.inbox_more_loading, class_name='quiet-button')),
                    class_name='space-y-4'),
                rx.el.div(
                    rx.el.p('Você ainda não tem conversas.', class_name='text-gray-300'),
                    rx.el.p('Abra o perfil de alguém que vocês dois seguem e use "Enviar mensagem".',
                            class_name='text-sm text-gray-400'),
                    class_name='message-empty'))))
    return shell('Mensagens', 'Conversas privadas com quem você segue e te segue.',
                 rx.cond(M.is_authenticated, content, _login_prompt()))


def _message_row(m):
    mine = m['mine'] == 'true'
    return rx.el.li(
        rx.el.div(
            rx.el.span(rx.cond(mine, 'Você: ', M.conversation['other_display_name'] + ': '), class_name='sr-only'),
            rx.el.p(m['body'], class_name='message-body'),
            rx.el.div(
                rx.el.time(m['time_label']),
                rx.cond(~mine, rx.el.button('Denunciar', type='button', on_click=M.open_message_report(m['id']),
                                            class_name='message-report-button',
                                            aria_label='Denunciar esta mensagem')),
                class_name='message-meta'),
            class_name='message-bubble'),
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


def _composer():
    return rx.el.form(
        rx.el.label('Escreva uma mensagem', html_for='message-composer', class_name='sr-only'),
        rx.el.textarea(id='message-composer', name='body', value=M.draft, on_change=M.set_draft,
                       max_length=MAX_BODY_CHARS, rows=3, enter_key_submit=True,
                       placeholder='Escreva uma mensagem…', disabled=M.sending | ~M.can_send,
                       aria_describedby='message-composer-help', class_name=INPUT + ' message-composer-input'),
        rx.el.div(
            rx.el.p('Enter envia; Shift+Enter quebra a linha.', id='message-composer-help',
                    class_name='message-composer-help'),
            rx.cond(M.show_counter,
                    rx.el.span(M.draft_length.to_string() + f'/{MAX_BODY_CHARS}', class_name='message-counter',
                               aria_live='polite')),
            rx.el.button(rx.cond(M.sending, 'Enviando…', 'Enviar'), type='submit',
                         disabled=M.sending | ~M.can_send, class_name=BUTTON),
            class_name='message-composer-actions'),
        rx.cond(M.send_error != '', rx.el.p(M.send_error, role='alert', class_name='text-sm text-red-400')),
        rx.cond((M.send_error == '') & (M.send_status != ''),
                rx.el.p(M.send_status, role='status', class_name='sr-only')),
        on_submit=M.send, class_name='message-composer', aria_label='Enviar mensagem')


def conversation_page():
    header = rx.el.div(
        rx.el.a(rx.icon('arrow-left', size=18), rx.el.span('Conversas'), href='/mensagens',
                class_name='message-back-link'),
        rx.cond(M.conversation['id'] != '', rx.el.div(
            avatar(M.conversation['other_avatar_url'], M.conversation['other_display_name']),
            rx.el.div(
                rx.el.h2(M.conversation['other_display_name'], class_name='message-thread-name'),
                rx.cond(M.conversation['other_username'] != '',
                        rx.el.a('@' + M.conversation['other_username'],
                                href='/perfil/' + M.conversation['other_user_id'], class_name='brand-yellow')),
                class_name='message-inbox-copy'),
            class_name='message-thread-identity')),
        class_name='message-thread-header')
    history = rx.el.div(
        rx.cond(M.history_has_more, rx.el.button(
            rx.cond(M.older_loading, 'Carregando…', 'Carregar mensagens anteriores'), type='button',
            on_click=M.load_older, disabled=M.older_loading, class_name='quiet-button message-older-button')),
        rx.cond(M.older_error != '', rx.el.p(M.older_error, role='alert', class_name='text-sm text-red-400')),
        rx.cond(M.messages.length() > 0,
                rx.el.ol(rx.foreach(M.messages, _message_row), class_name='message-list'),
                rx.cond(~M.history_loading & (M.history_error == ''),
                        rx.el.p('Nenhuma mensagem ainda. Diga olá!', class_name='message-empty'))),
        id='message-history', class_name='message-history', role='log', aria_live='polite',
        aria_label='Histórico da conversa', tab_index=0)
    content = rx.el.section(
        header,
        rx.cond(M.message_report_notice != '',
                rx.el.p(M.message_report_notice, role='status', class_name='message-notice')),
        rx.cond(M.history_loading & (M.messages.length() == 0),
                rx.el.p('Carregando conversa…', role='status', class_name='text-amber-300')),
        rx.cond(M.history_error != '', rx.el.div(
            rx.el.p(M.history_error, role='alert', class_name='text-red-400'),
            rx.el.button('Tentar novamente', type='button', on_click=M.refresh_conversation, class_name=BUTTON),
            class_name='message-empty')),
        rx.cond(M.conversation['id'] != '', rx.fragment(
            history,
            rx.cond(M.blocked_notice != '', rx.el.p(M.blocked_notice, role='status', class_name='message-notice')),
            rx.el.button('Atualizar conversa', type='button', on_click=M.refresh_conversation,
                         disabled=M.history_loading, class_name='quiet-button message-refresh-button'),
            _composer())),
        class_name='message-thread')
    return rx.fragment(
        shell('Conversa', 'Mensagens privadas entre vocês dois.',
              rx.cond(M.is_authenticated, content, _login_prompt())),
        _message_report_dialog())
