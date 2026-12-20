## Por quê

Ao escolher a foto de perfil ou o banner, aparece um aviso de que a imagem "será enviada ao Cloudinary ao salvar o perfil". O usuário não quer que o nome do provedor apareça para os membros. Ele pediu só um círculo de carregamento até a nova imagem aparecer.

## O que muda

- Sai o aviso que cita o Cloudinary ao preparar a foto e o banner. O mesmo vale para os rótulos "Capa para Cloudinary" do catálogo do admin, que viram "Capa" e "Nova capa".
- Enquanto a foto ou o banner escolhido é preparado, aparece um círculo de carregamento no editor.
- Depois de preparada, a foto de perfil aparece como prévia redonda, com o círculo até a imagem carregar. O banner continua só na memória (regra de segurança da change que o persistiu) e mostra o nome do arquivo.
- Ao salvar, o botão mostra um círculo e "Salvando…" e fica desativado até terminar.
- O banner do perfil mostra o círculo atrás da imagem até ela carregar.

Fora do escopo: mudar quando o envio acontece (continua ao salvar) e o avatar pequeno do cabeçalho.

## Capacidades

### Capacidades modificadas

- `user-profile`: retorno visual por carregamento, sem mensagem citando o provedor.

## Impacto

`state/social.py`, `pages/social.py`, `pages/admin.py`, `components/image_picker.py`, `assets/codeboxd.css` e os testes de perfil.
