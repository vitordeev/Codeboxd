"""Termos de Uso e Política de Privacidade (publicar-documentos-legais-headers, 18/12/2026).

Páginas estáticas e públicas. Os textos são um modelo para revisão humana, não
aconselhamento jurídico. `LEGAL_VERSION` precisa ser igual a `TERMS_VERSION`
(state/session.py), que é a versão gravada no aceite do cadastro.
"""
import reflex as rx

from .social import shell

LEGAL_VERSION = '2026-12-18'
LEGAL_DATE = '18/12/2026'
CONTACT_EMAIL = '[E-MAIL DE CONTATO]'
DPO_NAME = '[NOME DO ENCARREGADO]'

# Cada seção: (título, parágrafos, itens de lista).
TERMS_SECTIONS = (
    ('1. Objeto', (
        'O Codeboxd é uma rede social para registrar, avaliar e comentar filmes, séries, livros e '
        'animes, montar listas, seguir outros membros e conversar por mensagens privadas. Estes '
        'Termos regulam o uso da plataforma.',), ()),
    ('2. Cadastro e conta', (
        'Para publicar, comentar, avaliar ou enviar mensagens é preciso criar uma conta e aceitar '
        'estes Termos e a Política de Privacidade.',), (
        'Informe dados verdadeiros e mantenha sua senha em sigilo.',
        'A conta é pessoal e intransferível; você responde pelo que for feito nela.',
        'Menores de 18 anos devem usar a plataforma com autorização do responsável legal.',
    )),
    ('3. Conduta proibida', ('Não é permitido usar o Codeboxd para:',), (
        'publicar conteúdo ilegal, discurso de ódio, assédio, ameaças ou discriminação;',
        'divulgar dados pessoais de terceiros sem autorização;',
        'publicar conteúdo sexual explícito, violento ou que envolva menores;',
        'enviar spam, golpes, links maliciosos ou se passar por outra pessoa;',
        'violar direitos autorais ou de marca;',
        'tentar acessar contas, dados ou sistemas sem permissão, ou sobrecarregar o serviço.',
    )),
    ('4. Conteúdo do usuário e propriedade intelectual', (
        'Você mantém os direitos sobre o que publica (textos, avaliações, listas e imagens). Ao '
        'publicar, concede ao Codeboxd uma licença gratuita, não exclusiva e revogável com a '
        'exclusão do conteúdo, apenas para armazenar, exibir e distribuir esse conteúdo dentro da '
        'plataforma.',
        'Capas, títulos e sinopses do catálogo pertencem aos respectivos titulares e vêm de fontes '
        'externas, como o TMDB. A marca e o código do Codeboxd pertencem aos seus autores.'), ()),
    ('5. Moderação', (
        'A administração pode remover conteúdo que viole estes Termos ou a lei, com ou sem '
        'denúncia prévia, e registrar a ação tomada.',), ()),
    ('6. Denúncias', (
        'Qualquer membro pode denunciar posts, comentários, perfis e mensagens. As denúncias são '
        'analisadas pela administração, que decide sobre a remoção do conteúdo e outras medidas.',), ()),
    ('7. Bloqueio entre membros', (
        'Você pode bloquear outro membro. O bloqueio impede a troca de mensagens e reduz a '
        'interação entre as contas, e pode ser desfeito a qualquer momento.',), ()),
    ('8. Suspensão e banimento', (
        'Violações podem levar a advertência, remoção de conteúdo, suspensão temporária ou '
        'banimento da conta, conforme a gravidade e a reincidência. Casos graves podem ser '
        'comunicados às autoridades.',), ()),
    ('9. Mensagens privadas', (
        'As mensagens e as fotos enviadas em conversas ficam visíveis apenas aos participantes. '
        'Elas podem ser denunciadas e, nesse caso, analisadas pela moderação.',), ()),
    ('10. Limitação de responsabilidade', (
        'O serviço é oferecido como está, sem garantia de disponibilidade contínua. O Codeboxd não '
        'responde pelo conteúdo publicado pelos membros nem por informações de fontes externas do '
        'catálogo, sem prejuízo dos direitos garantidos por lei.',), ()),
    ('11. Alterações dos Termos', (
        'Estes Termos podem ser atualizados. A versão e a data ficam no topo desta página; '
        'mudanças relevantes serão avisadas na plataforma e poderão exigir novo aceite.',), ()),
    ('12. Lei aplicável e foro', (
        'Aplica-se a legislação brasileira, incluindo o Marco Civil da Internet, a LGPD e o Código '
        'de Defesa do Consumidor. Fica eleito o foro do domicílio do usuário.',), ()),
)

PRIVACY_SECTIONS = (
    ('1. Quem somos e como falar conosco', (
        f'O Codeboxd é o controlador dos dados pessoais tratados na plataforma. Pedidos sobre seus '
        f'dados devem ser enviados à administração pelo e-mail {CONTACT_EMAIL}. Encarregado pelo '
        f'tratamento de dados (DPO): {DPO_NAME}.',), ()),
    ('2. Dados coletados', ('Tratamos os seguintes dados:',), (
        'cadastro: nome, nome de usuário, e-mail e senha (armazenada apenas como hash, nunca em texto);',
        'perfil: bio, foto de perfil e banner;',
        'conteúdo: posts e imagens, comentários, avaliações e listas;',
        'relações: quem você segue, seus seguidores e bloqueios;',
        'mensagens privadas e fotos enviadas nas conversas;',
        'denúncias feitas ou recebidas;',
        'registros de acesso e de eventos (data, hora e endereço IP), para segurança;',
        'aceite dos Termos e desta Política, com versão e data.',
    )),
    ('3. Finalidades e bases legais (LGPD, art. 7º)', (), (
        'Execução de contrato: criar e manter sua conta, exibir seu conteúdo, entregar mensagens e '
        'recuperar a senha.',
        'Legítimo interesse: segurança, prevenção de fraude e abuso, moderação e melhoria do serviço.',
        'Cumprimento de obrigação legal: guarda de registros de acesso exigida pelo Marco Civil da '
        'Internet e atendimento a ordens de autoridades.',
        'Consentimento, onde aplicável, que pode ser revogado a qualquer momento.',
    )),
    ('4. Operadores e terceiros', (
        'Não vendemos dados pessoais. Para funcionar, o Codeboxd usa os seguintes serviços:',), (
        'Xano: banco de dados e API;',
        'Cloudinary: armazenamento e entrega de imagens;',
        'SendGrid: envio de e-mails de recuperação de senha;',
        'TMDB e outras fontes de catálogo: dados de filmes, séries, livros e animes;',
        'DeepL: tradução de descrições do catálogo, sem envio de dados pessoais;',
        'Netlify e Render: hospedagem do site e do servidor.',
    )),
    ('5. Transferência internacional', (
        'Alguns desses serviços armazenam ou processam dados fora do Brasil. Nesses casos, a '
        'transferência segue o art. 33 da LGPD e os compromissos contratuais de proteção de dados '
        'dos fornecedores.',), ()),
    ('6. Retenção', (), (
        'Os dados ficam guardados enquanto a conta estiver ativa.',
        'Após a exclusão da conta, os dados são apagados ou anonimizados em prazo razoável, exceto '
        'os registros mínimos exigidos por lei.',
        'Registros de acesso são guardados por 6 meses, conforme o art. 15 do Marco Civil da Internet.',
    )),
    ('7. Cookies', (
        'Usamos um único cookie, essencial: codeboxd_auth, que mantém sua sessão por até 24 horas. '
        'Não usamos cookies de analytics nem de publicidade; por isso não exibimos banner de '
        'consentimento de cookies.',), ()),
    ('8. Seus direitos (LGPD, art. 18)', ('Você pode pedir:',), (
        'confirmação de que tratamos seus dados e acesso a eles;',
        'correção de dados incompletos, inexatos ou desatualizados;',
        'exclusão dos dados e da conta;',
        'portabilidade dos dados;',
        'informação sobre com quem compartilhamos seus dados;',
        'revogação do consentimento, quando ele for a base legal.',
    )),
    ('9. Como exercer seus direitos', (
        f'Envie o pedido à administração pelo e-mail {CONTACT_EMAIL}, a partir do e-mail da conta. '
        'Responderemos em até 15 dias. Encarregado: ' + DPO_NAME + '.',), ()),
    ('10. Segurança', ('Medidas adotadas, entre outras:',), (
        'conexão HTTPS e headers de segurança no site;',
        'senhas guardadas apenas como hash;',
        'sessão com expiração e revogação;',
        'limite de tentativas de login;',
        'verificação de permissão no servidor antes de cada ação;',
        'chaves de serviços fora do código e com rotação prevista.',
    )),
    ('11. Crianças e adolescentes', (
        'Menores de 18 anos devem usar a plataforma com autorização do responsável legal. Em caso de dúvida, '
        'consulte o responsável antes de criar a conta.',), ()),
    ('12. Alterações desta Política', (
        'Esta Política pode ser atualizada. A versão e a data ficam no topo desta página; mudanças '
        'relevantes serão avisadas na plataforma.',), ()),
)


def _section(title, paragraphs, items) -> rx.Component:
    return rx.el.section(
        rx.el.h2(title, class_name='text-xl font-semibold mb-2'),
        *[rx.el.p(text, class_name='text-gray-300 leading-relaxed mb-2') for text in paragraphs],
        *([rx.el.ul(*[rx.el.li(item) for item in items],
                    class_name='list-disc pl-6 space-y-1 text-gray-300')] if items else []),
        class_name='space-y-2')


def _document(sections, other_label, other_href) -> rx.Component:
    return rx.el.article(
        rx.el.p(f'Versão {LEGAL_VERSION} · atualizada em {LEGAL_DATE}', class_name='text-sm text-gray-400'),
        rx.el.p('Modelo sujeito a revisão.', role='note',
                class_name='rounded-xl border border-amber-400/25 bg-amber-400/10 p-4'),
        *[_section(*section) for section in sections],
        rx.el.p('Veja também: ', rx.el.a(other_label, href=other_href, class_name='text-[#F5B300] underline'),
                class_name='text-sm text-gray-400'),
        class_name='max-w-3xl space-y-6')


def terms_page() -> rx.Component:
    return shell('Termos de Uso', 'Regras para usar o Codeboxd.',
                 _document(TERMS_SECTIONS, 'Política de Privacidade', '/privacidade'))


def privacy_page() -> rx.Component:
    return shell('Política de Privacidade', 'Como o Codeboxd trata seus dados pessoais.',
                 _document(PRIVACY_SECTIONS, 'Termos de Uso', '/termos'))
