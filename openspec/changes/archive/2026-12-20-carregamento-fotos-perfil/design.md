## Decisões

- **Flags simples no estado:** `profile_avatar_staging`, `profile_banner_staging` e `profile_saving`. Um evento rápido liga a flag antes do evento de upload, porque `on_drop` e `on_submit` recebem uma lista de eventos executados em ordem, com o estado enviado entre eles. O handler de preparo e o `save_profile` desligam a flag num `finally`, inclusive quando há erro ou retorno antecipado. `save_profile` continua sendo uma corrotina comum, porque os testes atuais a aguardam com `await`.
- **Prévia só da foto de perfil.** O avatar preparado já fica no diretório de upload, então a prévia usa `rx.get_upload_url`, como na prévia de imagem dos posts. O banner fica só na memória por decisão anterior, e um teste garante que nada é gravado em disco. Por isso o banner não ganha prévia.
- **Círculo em CSS puro** (`::before` atrás da imagem): a imagem cobre o círculo quando carrega, sem estado extra no servidor. Com `prefers-reduced-motion`, o giro fica lento.
