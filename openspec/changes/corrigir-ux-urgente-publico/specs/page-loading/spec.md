## ADDED Requirements

### Requirement: Página não encontrada própria
O site SHALL mostrar, para endereços inexistentes, uma página em português com o visual do site e caminhos de volta, e SHALL continuar abrindo normalmente as páginas dinâmicas servidas pelo mesmo arquivo de entrada.

#### Scenario: Endereço inexistente
- **WHEN** o visitante abre um endereço que não existe
- **THEN** vê "Esta página não existe." e os links "Ir para o início" e "Buscar uma obra"

#### Scenario: Página dinâmica
- **WHEN** o visitante abre `/obra/<id>` diretamente
- **THEN** a página da obra carrega, sem mostrar a 404 nem por um instante
