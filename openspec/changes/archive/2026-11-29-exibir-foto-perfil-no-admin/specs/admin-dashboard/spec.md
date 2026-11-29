## MODIFIED Requirements

### Requirement: Identificação compacta da pessoa administradora
As paginas administrativas MUST apresentar um controle de avatar circular para a sessao administrativa validada. O sistema MUST carregar a identidade do perfil atual ao abrir uma pagina administrativa protegida, de modo que a foto salva no perfil principal seja exibida no cabecalho sem exigir a abertura do menu. Ao ativar o controle, o sistema MUST mostrar o nome de exibicao, o nome de usuario e o cargo da sessao atual. A identidade e o cargo MUST vir de dados verificados pelo servidor, e a interface MUST oferecer fallback legivel enquanto os dados carregam, quando nao houver avatar ou quando o perfil nao puder ser obtido. Sempre que o menu de identidade for aberto, o painel MUST atualizar esses dados do perfil atual, incluindo a foto, sem reutilizar uma resposta antiga da mesma sessao.

#### Scenario: Avatar atual aparece ao abrir o painel
- **WHEN** uma administradora com foto salva abre uma pagina administrativa protegida
- **THEN** o sistema carrega a identidade administrativa e exibe a mesma foto do perfil principal no cabeçalho sem exigir que o menu seja aberto

#### Scenario: Perfil sem foto ou indisponível durante o carregamento
- **WHEN** a pagina administrativa abre e o perfil nao possui foto ou ainda esta sendo carregado
- **THEN** o cabecalho apresenta um fallback visual legivel e nao bloqueia a navegacao administrativa

#### Scenario: Perfil sem foto ou dados complementares
- **WHEN** a sessao administrativa nao possui foto ou algum dado opcional de perfil
- **THEN** o cabecalho mostra um fallback visual e usa somente os dados disponiveis da sessao sem bloquear a navegacao

#### Scenario: Administradora abre os dados da propria sessao
- **WHEN** uma administradora autenticada ativa seu avatar no cabecalho
- **THEN** o painel mostra o nome, o nome de usuario e o cargo administrativo associados a sessao atual

#### Scenario: Foto de perfil atualizada no site
- **WHEN** a administradora salva uma nova foto no perfil do site e abre novamente o menu administrativo
- **THEN** o painel busca o perfil atual e mostra a nova foto sem exigir novo login

#### Scenario: Pessoa sem acesso administrativo tenta obter a identidade administrativa
- **WHEN** uma pessoa visitante ou membro solicita os dados destinados ao cabecalho administrativo
- **THEN** o backend rejeita a solicitacao sem revelar dados administrativos
