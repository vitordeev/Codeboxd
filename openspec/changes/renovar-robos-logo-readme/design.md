## Decisões

- **SVG gerado por script.** O mascote atual é um PNG pintado. Para manter a mesma forma em várias poses, o robô foi redesenhado em formas simples: cabeça, corpo, braços em dois segmentos com cinemática direta, pernas e botas. Cada cena só muda os ângulos dos braços, a inclinação da cabeça, os olhos e o objeto. Paleta de cinco papéis: corpo `#1b1a1f`, amarelo `#f5c810`, oliva `#8a8152`/`#5e5836`, creme `#efe6c8` e contorno `#060608`, com contorno único de 3 px. Cada SVG tem menos de 6 KB (o limite da spec é 30 KB).
- **Fundo circular `#2a2618`** atrás do robô. Um robô preto sobre o fundo escuro do site some; o disco quente dá contraste sem sombra difusa.
- **Braço levantado na frente da cabeça.** A cabeça é grande, como no original, e escondia o braço erguido. As cenas com a mão no alto desenham esse braço depois da cabeça.
- **Imagens decorativas.** Todas usam `alt=""` e `aria-hidden`, porque a mensagem ao lado já diz tudo. Largura e altura ficam reservadas para não deslocar o conteúdo.
- **Logo.** O conceito fica igual (marca reconhecida); muda a execução: faces sólidas, amarelo na tampa e na face esquerda, face direita preta com "play" amarelo e a fita da tampa. O favicon é um ICO com PNGs de 16, 32 e 48 px gerados do SVG.
- **README.** Declara que é um projeto acadêmico, sem disciplina nem instituição, como o usuário pediu. Tem o crédito exigido pelo TMDB e não traz nenhum segredo nem dado pessoal.

## Riscos

- Mudança visual percebida em todas as telas de acesso. Mitigação: prévia aprovada pelo usuário e capturas em 390 e 1440 px.
