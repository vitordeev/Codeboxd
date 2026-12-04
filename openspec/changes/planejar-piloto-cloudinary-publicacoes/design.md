## Escopo e preparação

- Usar prefixo piloto-cloudinary-20261130 mais sufixo único por execução. Criar contas descartáveis dedicadas de autoria e leitura. Usar obra de teste aprovada; se for uma referência preexistente, apenas vinculá-la. Usar imagens sintéticas sem dados pessoais.
- Manter inventário privado por execução com IDs das contas, posts, linhas de journal, chaves de operação e public_id/asset_id. O prefixo identifica a execução no conteúdo e inventário; se o contrato gera public_id automaticamente, registrar o identificador real sem alterar o formato exigido. Preferir namespace de teste quando compatível com o contrato. Nenhuma remoção por prefixo ou por busca ampla.
- Com o plano aprovado, iniciar pela 3.2: backup das definições publicadas fora do repositório, verificar integridade e capacidade de restauração, comparar contratos e capturar o estado inicial dos gates. Guardar somente nomes de variáveis e estados booleanos nas evidências.
- Seguir 3.3 a 3.7 em ordem. Apresentar o diff e o impacto antes de cada autorização para publicar, ligar CLOUDINARY_POST_IMAGES_CONTRACT_READY e, por último, ligar CLOUDINARY_UPLOADS_ENABLED. A flag global afeta clientes elegíveis na branch live. Se o acesso ao upload não puder ser confinado às contas de teste, exigir aprovação explícita dessa exposição na janela ou interromper antes de ligar a flag.

## Claim e aceite

1. Usar linha de journal descartável e elegível, sem referências, com dados de teste e sem chamar destroy. Registrar o valor de updated_at lido do Xano, sua precisão e a conversão para inteiro epoch em ms.
2. Com uma fixture separada por tentativa que possa avançar o estado, conferir igualdade exata, mesmo instante expresso em UTC e com offset, diferenças de 1 ms e, se a origem expuser frações menores, verificar a precisão aceita sem arredondamento silencioso. Em concorrência, ler a versão, alterar a linha descartável, verificar que o timestamp mudou e enviar o timestamp antigo. Esperar rejeição sem claim novo. Após um claim válido, reler estado, referência e identidade. Registrar HTTP, código de erro ou estado observado, sem credenciais. Qualquer falha ou ambiguidade interrompe a limpeza real.
3. No navegador, criar post com imagem, reler a publicação por outra sessão, editar mantendo a imagem, substituir e remover a imagem. Conferir URL, identidade e associação ao post em leituras independentes. Testar falha de upload e falha depois do envio antes da confirmação: nenhum sucesso falso, nenhuma duplicata, versão anterior intacta em edição e asset pendente identificado no inventário. Testar nova tentativa controlada sem repetir escrita ambígua.

## Reversão e verificação final

| Recurso | Encerramento | Leitura independente |
| --- | --- | --- |
| Post e interações descartáveis | Remover pelos IDs inventariados usando o fluxo autorizado. | Nova sessão confirma ausência por ID e no feed; consultar vínculos associados. |
| Asset Cloudinary | Verificar zero referências e identidade do asset antes de qualquer remoção individual autorizada. | Nova consulta autenticada confirma ausência pelo identificador exato. |
| Journal e fixture de claim | Encerrar estados pendentes pelo contrato aprovado. Remover apenas se o contrato e a retenção permitirem; caso contrário registrar estado terminal e retenção prevista. | Reler linha por ID e verificar ausência de referências e de claim ativo. |
| Contas descartáveis | Desativar após verificar dados associados, revogar sessão quando aplicável. | Leitura administrativa confirma desativação; a sessão de teste não autentica. |
| Obra de teste | Preservar referência preexistente. Se houver obra criada e descarte aprovado, remover pelo ID após desfazer os vínculos. | Confirmar a presença ou ausência esperada por ID. |

Em falha, interromper novas escritas, inventariar resultados ambíguos por leitura e aplicar somente a reversão aprovada. Fechar primeiro o gate de uploads, depois o gate do contrato se ele tiver sido aberto pelo piloto, e restaurar a configuração local. Se for necessária reversão de contrato, usar o backup após aprovação do delta inverso e verificar a definição relida. Se o claim falhar, manter o asset isolado e registrar a pendência para revisão; nenhuma limpeza real. O estado final esperado é caminho legado disponível, gates no estado seguro aprovado, dados reais preservados e cada item do inventário removido, desativado ou retido em estado terminal documentado. Qualquer desvio permanece aberto.
