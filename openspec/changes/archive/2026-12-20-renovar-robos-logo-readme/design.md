## Decisões

- **SVG gerado por script.** O mascote atual é um PNG pintado. Para manter a mesma forma em várias poses, o robô foi redesenhado em formas simples: cabeça, corpo, braços em dois segmentos com cinemática direta, pernas e botas. Cada cena só muda os ângulos dos braços, a inclinação da cabeça, os olhos e o objeto. Paleta base: grafite `#2d2b35`, amarelo `#f5c810`, oliva `#aaa06a`, creme `#f4ecd4` e contorno quente `#1a1511` de 3,5 px. Os objetos podem ter um toque de cor (pipoca, coração, carta). Cada SVG tem até 6 KB (o limite da spec é 30 KB).
- **Segunda versão do estilo, pedida pelo usuário** ("está com cara de IA, preciso de algo mais bonitinho"): braços e pernas de borracha (curvas), mãos de luva com polegar, olhos grandes com brilho, bochechas coradas, boca expressiva, antena com lâmpada, corpo em forma de pera com o selo "play" e expressões por cena (coração em curtir, espiral no 404, olhar de tédio no vazio). O disco de fundo genérico saiu. O corpo ficou cinza-grafite `#2d2b35`, para se destacar do fundo escuro do site, e a sombra no chão ganhou um tom amarelo suave.
- **Braço levantado na frente da cabeça.** A cabeça é grande, como no original, e escondia o braço erguido. As cenas com a mão no alto desenham esse braço depois da cabeça.
- **Imagens decorativas.** Todas usam `alt=""` e `aria-hidden`, porque a mensagem ao lado já diz tudo. Largura e altura ficam reservadas para não deslocar o conteúdo.
- **Logo.** O conceito fica igual (marca reconhecida); muda a execução: faces sólidas, amarelo na tampa e na face esquerda, face direita preta com "play" amarelo e a fita da tampa. O favicon é um ICO com PNGs de 16, 32 e 48 px gerados do SVG.
- **README.** Declara que é um projeto acadêmico, sem disciplina nem instituição, como o usuário pediu. Tem o crédito exigido pelo TMDB e não traz nenhum segredo nem dado pessoal.

## Riscos

- Mudança visual percebida em todas as telas de acesso. Mitigação: prévia aprovada pelo usuário e capturas em 390 e 1440 px.
