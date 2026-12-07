# Roteiro — apresentação para a turma de Biologia

Gerado por `scripts/gerar_pptx_biologia.py`, da mesma fonte que as notas do apresentador em `Apresentacao_Biologia.pptx`. Para mudar uma fala, edite o script e regere os dois.

## Em uma frase

> Medir cada peça separadamente mudou a conclusão: sem o mestre, a nova arquitetura e o filtro de ruído funcionam.

**Duração prevista:** 29:00 de fala, deixando 1:00 de folga dentro dos 30 minutos. **Público:** alunos de Biologia, sem formação em computação.

**Três regras de tradução, para a apresentação inteira:**

1. Acurácia vira **acertos a cada 100 cantos** ("0,66" é "66 de cada 100").
2. Diferenças são sempre comparadas com a **variação natural entre réplicas** (± 1,4).
3. Termo técnico só com tradução na mesma frase: destilação = mestre e aprendiz; PCEN = filtro de ruído (adaptação sensorial); parâmetros = "botões" que o treino ajusta; contas por clipe = custo de bateria.

## Mapa do tempo

| # | Lâmina | Bloco | Duração | Começa em |
|---|---|---|---|---|
| 1 | Ensinar um chip a reconhecer aves | Por que isso importa | 30 s | 0:00 |
| 2 | Gravadores autônomos não são tão autônomos | Por que isso importa | 90 s | 0:30 |
| 3 | E se o próprio gravador reconhecesse a ave? | Por que isso importa | 75 s | 2:00 |
| 4 | BioDCASE 2026: bioacústica em hardware minúsculo | Por que isso importa | 60 s | 3:15 |
| 5 | 10 espécies europeias e uma categoria de ruído urbano | Por que isso importa | 75 s | 4:15 |
| 6 | O ponto de partida: como o modelo do desafio ouve | Por que isso importa | 75 s | 5:30 |
| 7 | O que fiz, em 7 etapas | O que fizemos | 75 s | 6:45 |
| 8 | Antes de medir, calibrar a balança | O que fizemos | 90 s | 8:00 |
| 9 | Mestre e aprendiz: o pequeno aprende com o grande | O que fizemos | 90 s | 9:30 |
| 10 | O aprendiz nunca foi testado sem o mestre | O que fizemos | 60 s | 11:00 |
| 11 | Por que vale medir sem o mestre | O que fizemos | 60 s | 12:00 |
| 12 | Como o aprendiz ouve: as camadas do Lite-Perch | O que fizemos | 90 s | 13:00 |
| 13 | Duas peças inspiradas em como os animais ouvem | O que fizemos | 105 s | 14:30 |
| 14 | Um experimento fatorial, como no campo | O que fizemos | 90 s | 16:15 |
| 15 | Como ler os números daqui em diante | O que encontramos | 75 s | 17:45 |
| 16 | A nova arquitetura, sozinha, acerta 5 cantos a mais em cada 100 | O que encontramos | 90 s | 19:00 |
| 17 | O filtro de ruído também ajuda sem o mestre | O que encontramos | 90 s | 20:30 |
| 18 | Onde o modelo acerta e onde ainda confunde | O que encontramos | 90 s | 22:00 |
| 19 | Mais acertos custam mais memória e mais bateria | O que encontramos | 90 s | 23:30 |
| 20 | O que de fato mostramos — e o que não mostramos | Fechamento | 105 s | 25:00 |
| 21 | Com mais tempo, o que faríamos | Fechamento | 90 s | 26:45 |
| 22 | Medir cada peça separadamente mudou a conclusão | Fechamento | 45 s | 28:15 |

**Pontos de controle.** Se estiver atrasado em algum deles, use as instruções "Se o tempo apertar" das lâminas seguintes.

- Ao abrir a lâmina 7: relógio em **6:45**
- Ao abrir a lâmina 15: relógio em **17:45**
- Ao abrir a lâmina 20: relógio em **25:00**

## Bloco 1 · Por que isso importa (6:45)

### 1 · Ensinar um chip a reconhecer aves

*0:00 – 0:30 · 30 s*

**Fale:**

> Boa tarde. Vou mostrar como se ensina um chip do tamanho de uma unha a reconhecer aves pelo canto, e o que descobrimos ao reconstruir, peça por peça, a solução de uma das equipes de uma competição internacional.
>
> A imagem ao lado é o que o computador "vê" de 3 segundos de gravação: um sonograma, que vocês conhecem bem.

**Transição:** *Começo pelo problema de campo, que é de vocês.*

### 2 · Gravadores autônomos não são tão autônomos

*0:30 – 2:00 · 90 s*

**Fale:**

> No monitoramento acústico passivo, deixa-se um gravador no campo. Cada um custa de 100 a 700 dólares, e a bateria dura de 200 a 500 horas: poucas semanas.
>
> Cada troca de bateria ou de cartão exige uma viagem. E o trabalho não acaba aí: semanas de áudio precisam ser ouvidas ou processadas depois.
>
> A pergunta é: o próprio gravador pode fazer parte desse trabalho?

**Pergunte à turma:** Alguém aqui já precisou trocar bateria ou cartão de um gravador em campo?

**Transição:** *A ideia que motiva o desafio é justamente essa.*

### 3 · E se o próprio gravador reconhecesse a ave?

*2:00 – 3:15 · 75 s*

**Fale:**

> Se o aparelho reconhece a ave, ele grava só o que interessa: a bateria dura mais, o cartão enche menos, há menos viagens. E um ganho de privacidade: gravações de campo capturam vozes de pessoas que não sabem que foram gravadas.
>
> O preço é o chip. Ele tem cerca de 512 KB de memória, umas 30 mil vezes menos que um notebook, menos do que ocupa uma única foto de celular. Não tem placa de vídeo e consome miliwatts. O desafio inteiro é caber nisso.

**Transição:** *Foi esse o desafio que escolhemos replicar.*

### 4 · BioDCASE 2026: bioacústica em hardware minúsculo

*3:15 – 4:15 · 60 s*

**Fale:**

> O BioDCASE é uma competição científica internacional. Na Tarefa 3, o modelo ouve 3 segundos de áudio e diz qual das 11 categorias está ali, rodando dentro de um chip chamado ESP32-S3.
>
> São quatro critérios, cada um com ranking próprio: ser o mais preciso não basta se o modelo não couber ou demorar demais.
>
> O desafio encerrou em junho de 2026, e isso foi o que nos permitiu trabalhar: temos o código oficial, o ranking e os relatórios das equipes.

**Se o tempo apertar:** Diga só "quatro critérios, cada um com ranking próprio" e passe.

**Transição:** *Vejam com quais espécies.*

### 5 · 10 espécies europeias e uma categoria de ruído urbano

*4:15 – 5:30 · 75 s*

**Fale:**

> Dez espécies comuns na Europa e uma categoria de ruído urbano: o "nada", que o modelo precisa reconhecer para não disparar à toa.
>
> 200 clipes para treinar e 50 para testar por categoria. É pouco, e isso vai importar.
>
> Reparem em dois pares que vão reaparecer: os dois chapins, da mesma família, Paridae; e melro e tordo-pinto, do mesmo gênero, Turdus.

**Pergunte à turma:** Antes de ver os resultados: quais espécies vocês acham que o modelo mais confunde? (A resposta vem na lâmina 18.)

**Transição:** *Antes do trabalho em si, o ponto de partida: o modelo do desafio.*

### 6 · O ponto de partida: como o modelo do desafio ouve

*5:30 – 6:45 · 75 s*

**Fale:**

> Antes do trabalho em si, o ponto de partida: o modelo que os organizadores entregam a todas as equipes. Ele trata o som como uma imagem.
>
> Primeiro, os 3 segundos viram um sonograma de 40 faixas de frequência, numa escala que imita o ouvido humano.
>
> Depois, três camadas de "lupas" percorrem essa imagem procurando padrões: primeiro traços simples, depois combinações, como notas e trinados. E a imagem vai encolhendo, guardando só o sinal mais forte de cada região. É isso que deixa o modelo barato.
>
> Então ele resume o clipe inteiro, anotando quanto cada padrão apareceu, e transforma esse resumo em 11 notas, uma por categoria. A maior é a resposta.
>
> O ponto fraco: cada lupa enxerga menos de um segundo de cada vez, e o resumo mistura tudo. O modelo sabe quais padrões apareceram, mas pouco sobre como eles se encadeiam: é uma lista de ingredientes sem a receita. Guardem isso, porque é o que a nova arquitetura muda.

**Transição:** *Agora, as etapas do trabalho, em ordem.*

## Bloco 2 · O que fizemos (11:00)

### 7 · O que fiz, em 7 etapas

*6:45 – 8:00 · 75 s*

**Fale:**

> O trabalho, em 7 etapas. O ponto importante: o objetivo não era ganhar o desafio, mas medir uma coisa que ninguém tinha medido.
>
> As etapas 1 e 2 preparam o terreno; 3 e 4 reconstroem; 5 e 6 testam; a 7 conclui.
>
> As duas em laranja são as que tornam isto ciência e não cópia: achar a pergunta e desenhar um experimento que a responda.
>
> A trilha de bolinhas no canto das próximas lâminas mostra em que etapa estamos.

**Transição:** *Etapa 1: a balança.*

### 8 · Antes de medir, calibrar a balança

*8:00 – 9:30 · 90 s*

**Fale:**

> Antes de qualquer medida, rodamos o código oficial sem mudar nada, três vezes. Deu 57,8 acertos em 100, contra 56,5 publicados: dentro da variação. E o número de contas por clipe bateu até a unidade. Isso prova que o nosso ambiente reproduz o oficial.
>
> Depois escolhemos quem estudar. O 1º lugar foi descartado: o ganho dele vem de 19 modelos-professores que o relatório não descreve, então é impossível refazer. Ficamos com o 8º, Guimarães e Falk, do Canadá: método bem descrito, embora sem código publicado.
>
> Replicar não é escolher o melhor; é escolher o que dá para refazer.

**Transição:** *Para entender a lacuna, primeiro a técnica central deles.*

### 9 · Mestre e aprendiz: o pequeno aprende com o grande

*9:30 – 11:00 · 90 s*

**Fale:**

> Para entender a lacuna, primeiro a técnica central dos autores: mestre e aprendiz, que em computação se chama destilação.
>
> O mestre é o Perch 2.0, do Google: um modelo já consolidado, treinado com uma enorme coleção de sons de aves. Tem cerca de 12 milhões de botões e acerta 89 em 100. Mas não cabe no chip.
>
> O aprendiz é o Lite-Perch, criado pelos autores: 81 mil botões, cerca de 150 vezes menor. Atenção ao nome: ele não é um Perch encolhido; é outro modelo, que aprende com o Perch.
>
> No treino, cada canto vai para os dois. O gabarito só diz "tentilhão". O mestre diz "tentilhão, mas parece um pouco tordo-pinto", e o aprendiz é corrigido para imitar essa resposta, inclusive as dúvidas. Assim aprende quais espécies se parecem. Os números na lâmina são ilustrativos.
>
> Ele também copia a impressão interna do mestre, o jeito como o mestre descreve o som por dentro: é a "dica do mestre" que vai aparecer na tabela.
>
> Terminado o treino, o mestre fica em casa: só o aprendiz vai para o chip. É como o filhote de mandarim, que aprende o canto imitando um tutor adulto.

**Transição:** *Agora, a tabela deles.*

### 10 · O aprendiz nunca foi testado sem o mestre

*11:00 – 12:00 · 60 s*

**Fale:**

> Agora a tabela deles. Eles partiram do modelo do desafio, o mesmo da lâmina 6, e foram somando uma peça por linha: o mestre, o filtro de ruído, a dica do mestre e, só no último degrau, a nova arquitetura.
>
> Reparem na última coluna: do segundo degrau em diante, o mestre está sempre presente. Então quanto vale o filtro de ruído sozinho? E a arquitetura sozinha? Ninguém sabe.
>
> É como avaliar um cursinho só com alunos que já têm professor particular.
>
> Essa é a nossa pergunta: quanto de cada peça sobra para quem não tem o mestre?

**Transição:** *E por que essa pergunta importa?*

### 11 · Por que vale medir sem o mestre

*12:00 – 13:00 · 60 s*

**Fale:**

> Por que gastar um experimento inteiro com essa pergunta? Por três motivos.
>
> Para quem vai usar: treinar com o mestre exige rodar um modelo gigante sobre cada canto do treino. Nem todo grupo de pesquisa tem essa estrutura. Saber o que funciona sem ele serve a quem não tem.
>
> Para a ciência: com o mestre sempre presente, parte do ganho atribuído a cada peça pode ser, na verdade, do mestre. Separar é o único jeito de saber a quem dar o crédito, como testar um remédio sozinho, e não só junto com outro.
>
> E para o chip: cada peça tem um custo em memória e bateria. Saber quanto cada uma rende diz o que vale a pena levar.
>
> Replicar não é copiar o número final; é testar se cada afirmação se sustenta.

**Transição:** *Para responder, primeiro, como o aprendiz ouve.*

### 12 · Como o aprendiz ouve: as camadas do Lite-Perch

*13:00 – 14:30 · 90 s*

**Fale:**

> Esta é a arquitetura do aprendiz, que reconstruímos. Comparem com o modelo do desafio que vimos antes: a ideia é a mesma, tratar o som como imagem, mas cada camada muda.
>
> Primeiro, o sonograma passa por um filtro de ruído. Depois, a primeira camada de lupas já nasce como detectores de trinados. Essas são as duas peças da próxima lâmina.
>
> Em seguida, uma camada junta as 40 faixas de frequência num perfil por instante. A imagem encolhe só na altura, nunca no tempo.
>
> Então vem a camada do tempo: lupas que dão passos cada vez maiores enxergam cerca de 2 segundos de uma vez, contra menos de 1 no modelo do desafio. Pegam o encadeamento: a receita, não só os ingredientes.
>
> Por fim, o resumo anota, para cada padrão, a média e a variação ao longo do clipe, e decide entre as 11 categorias.

**Transição:** *Agora, as duas peças inspiradas na biologia.*

### 13 · Duas peças inspiradas em como os animais ouvem

*14:30 – 16:15 · 105 s*

**Fale:**

> São duas peças, e as duas vêm da biologia da audição.
>
> A primeira, o filtro PCEN, funciona como adaptação sensorial. No sonograma, a faixa clara embaixo é ruído constante; o pio da coruja é o traço fino perto de 0,9 kHz. O filtro aprende o fundo de cada faixa de frequência e o desconta, como o ouvido deixa de perceber a geladeira.
>
> A segunda, os filtros de Gabor, vem da neurociência: a primeira camada do modelo nasce imitando os campos receptivos de neurônios do córtex auditivo, detectores de trinados e de notas que sobem e descem.
>
> Os autores não publicaram código. Escrevemos do zero a partir do texto, e conferimos: exatamente 81.451 parâmetros, como declarado, e o arquivo final a 4,5% do deles.

**Transição:** *Com as peças em mãos, desenhamos o teste.*

### 14 · Um experimento fatorial, como no campo

*16:15 – 17:45 · 90 s*

**Fale:**

> Aqui vocês estão em casa. Para separar o efeito do adubo e da irrigação, não se testa os dois juntos: testam-se as quatro combinações. Fizemos o mesmo: arquitetura original ou nova, com ou sem filtro de ruído.
>
> E réplicas: o treino de um modelo tem variação natural. Dois treinos idênticos dão resultados um pouco diferentes, como duas parcelas com o mesmo tratamento. Três réplicas de cada, 12 treinos.
>
> Com isso medimos a variação natural: cerca de 1,4 acerto em 100. Qualquer diferença menor que isso não conta.

**Transição:** *Antes dos resultados, como ler os números.*

## Bloco 3 · O que encontramos (7:15)

### 15 · Como ler os números daqui em diante

*17:45 – 19:00 · 75 s*

**Fale:**

> Vou falar sempre em acertos a cada 100 cantos que o modelo nunca ouviu.
>
> Três referências: chutando ao acaso, com 11 categorias, acerta-se 9. O gigante que não cabe no chip acerta 89. Os nossos modelos ficam entre 61 e 69.
>
> E guardem o ± 1,4: é o tamanho da variação natural.

**Pergunte à turma:** Pelo sonograma que vimos: vocês acham que o filtro de ruído vai ajudar?

**Transição:** *Resultado 1.*

### 16 · A nova arquitetura, sozinha, acerta 5 cantos a mais em cada 100

*19:00 – 20:30 · 90 s*

**Fale:**

> O controle acerta 61. Com só a nova arquitetura, 66: cinco a mais em cada 100. Dito de outro jeito, os erros caem de 39 para 34, 13% a menos.
>
> A diferença é quase 4 vezes a variação natural: é um resultado firme.
>
> E o curioso: os autores atribuíam à arquitetura só +3, sempre com o mestre presente. Sozinha, ela rende mais.
>
> As outras duas barras usam o filtro de ruído, que vem a seguir.

**Transição:** *E o filtro de ruído?*

### 17 · O filtro de ruído também ajuda sem o mestre

*20:30 – 22:00 · 90 s*

**Fale:**

> Agora o filtro de ruído.
>
> [Imagem] O mesmo clipe da coruja, sem e com o filtro: o ruído grave constante some e o canto se destaca, como na adaptação sensorial.
>
> Sozinho, no modelo do desafio, o filtro rende 4 acertos a mais em cada 100: de 61 para 65, três vezes a variação natural.
>
> Junto da nova arquitetura, chega a 68,7: o melhor resultado sem o mestre.
>
> Os ganhos somam em parte: sozinhas, as peças rendem 5 e 4; juntas, 7,5. Faz sentido, porque as duas ajudam a separar o canto do fundo.
>
> E os autores mediram +5,2 para o filtro com o mestre. Então o ganho dele também não depende do mestre.

**Se o tempo apertar:** Pule o parágrafo de "somam em parte".

**Transição:** *E espécie por espécie?*

### 18 · Onde o modelo acerta e onde ainda confunde

*22:00 – 23:30 · 90 s*

**Fale:**

> Cada barra é quantos clipes, de 50, o modelo acertou.
>
> Ruído e coruja: quase sempre certos. Separar ave de não-ave é fácil; o difícil é dizer qual ave.
>
> Os maiores ganhos foram tordo-pinto, felosa-comum e pato-real.
>
> E os chapins, lembram da pergunta? Continuam se confundindo: mesma família, cantos parecidos.
>
> Uma ressalva honesta: isto é uma réplica de cada modelo, com 50 clipes por espécie. Chapim-azul e pica-pau até caíram um pouco, mas diferenças de 4 ou 5 numa espécie podem ser acaso.

**Transição:** *E o que custa esse ganho?*

### 19 · Mais acertos custam mais memória e mais bateria

*23:30 – 25:00 · 90 s*

**Fale:**

> Nada é de graça. A nova arquitetura acerta mais, mas o arquivo no chip cresce 35% e o número de contas por clipe é 5 vezes maior. Num aparelho a bateria, isso é mais tempo e mais energia para cada decisão.
>
> Por que tantas contas? Para enxergar trechos longos, o Lite-Perch mantém a imagem grande até o fim, em vez de encolhê-la logo no começo como o modelo do desafio.
>
> E a armadilha: o modelo novo tem 16% menos parâmetros, os "botões" que o treino ajusta. Muita gente leria isso como "menor e mais barato". É o contrário. Contar parâmetros não mede o custo num chip.

**Se o tempo apertar:** Pule o cartão escuro da armadilha; fale só dos três números.

**Transição:** *Resumindo o que fica.*

## Bloco 4 · Fechamento (4:00)

### 20 · O que de fato mostramos — e o que não mostramos

*25:00 – 26:45 · 105 s*

**Fale:**

> Quatro coisas que mostramos, com dados. [Ler os quatro itens da esquerda.]
>
> E quatro que não mostramos, e é importante dizer. [Ler os da direita.]
>
> O primeiro da direita: os autores não publicaram o código, então reconstruímos o filtro pelo texto e não há como garantir que é idêntico.

**Transição:** *Com mais tempo...*

### 21 · Com mais tempo, o que faríamos

*26:45 – 28:15 · 90 s*

**Fale:**

> Em ordem de prioridade.
>
> Em dias: comprar a placa, para medir tempo e bateria reais; e combater a "decoreba". O modelo acerta quase tudo no treino e bem menos em clipes novos, sinal de que decora em vez de aprender. Variar os dados ensina a generalizar.
>
> Em semanas: levar o filtro de ruído ao chip, que agora sabemos que vale a pena, e enxugar as contas da arquitetura para caber no orçamento de bateria.
>
> Com mais fôlego: o mestre e os 86 mil clipes do Xeno-canto, que deram a maior fatia do ganho deles: chegaram a 76,5.

**Transição:** *Para fechar.*

### 22 · Medir cada peça separadamente mudou a conclusão

*28:15 – 29:00 · 45 s*

**Fale:**

> Se fica uma coisa: medir cada peça separadamente mudou a conclusão. Os autores só mediram as peças junto com o mestre. Sem ele, as duas funcionam: a arquitetura rende cinco acertos a mais em cada 100; o filtro, quatro.
>
> É o mesmo princípio de um experimento fatorial, e vale para modelos e para organismos. Obrigado.

## Perguntas prováveis da turma

**Por que não mandar o áudio para um computador potente, na nuvem?**

No campo raramente há internet, e transmitir áudio gasta muito mais bateria que processá-lo no próprio chip. Também há a questão de privacidade: decidir no aparelho e descartar o resto evita guardar vozes de pessoas.

**66 acertos em 100 é bom?**

Depende da referência. O acaso dá 9; o mestre gigante, que não cabe no chip, dá 89. A comparação justa é com o nosso controle, 61, treinado nas mesmas condições. As equipes do topo do desafio passaram de 74 usando o mestre e dados extras, que ficaram fora do nosso escopo, e foram medidas noutro conjunto de teste.

**Funcionaria com aves do Brasil?**

Não diretamente: o modelo só conhece estas 11 categorias e teria que ser retreinado com gravações daqui. O método, sim, se aplica igual.

**O filtro e a arquitetura somam os ganhos?**

Em parte. Sozinhos, rendem +4 e +5; juntos, +7,5, e não +9. As duas peças se sobrepõem um pouco: ambas ajudam a separar o canto do fundo.

**Vocês testaram no chip de verdade?**

Não. Sem a placa, medimos o tamanho do arquivo e o número de contas, mas não o tempo nem a bateria. O simulador oficial não funciona, segundo os próprios organizadores.

**O Lite-Perch é uma versão reduzida do Perch?**

Não. É outro modelo, criado pelos autores, com arquitetura própria e cerca de 81 mil parâmetros. O Perch 2.0 é um modelo consolidado do Google, muito maior, que serve só de professor durante o treino. O nome homenageia o mestre; no chip vai só o aluno.

**O que é um parâmetro?**

Um número ajustável do modelo, como um botão que o treino vai girando até o modelo acertar mais. O modelo novo tem cerca de 81 mil.

**E quando duas aves cantam ao mesmo tempo?**

Neste desafio cada clipe tem um único rótulo e foi recortado com a vocalização no centro. Em campo seria mais difícil: é uma limitação do conjunto de dados.

## Números para ter na ponta da língua

| O quê | Valor | Como dizer |
|---|---|---|
| Controle (arquitetura original) | 0,611 | 61 acertos em 100 |
| Só a nova arquitetura | 0,664 | 66 em 100: +5, ou 13% menos erros |
| Só o filtro de ruído | 0,652 | +4: firme, cerca de 3 vezes a variação |
| As duas juntas | 0,687 | 68,7 em 100: o melhor sem o mestre |
| Variação natural entre réplicas | 1,36 pp | ± 1,4 acerto em 100 |
| Acaso (11 categorias) | 0,091 | 9 em 100 |
| Mestre Perch 2.0 | 0,893 | 89 em 100, não cabe no chip |
| Sistema completo dos autores | 0,765 | 76,5 em 100, com mestre e dados extras |
| Baseline oficial reproduzido | 0,578 contra 0,565 | dentro da variação |
| Tamanho do arquivo | 108 → 147 KB | 35% maior |
| Contas por clipe | 23,3 → 114,6 milhões | 5 vezes mais |
| Parâmetros | 97.163 → 81.451 | 16% menos, e mesmo assim mais caro |

Fontes: `Resultados/fiel/RESULTADO_FINAL.md`, `ESTADO.md` e as matrizes de confusão da execução 1 de `S0b_fiel` e `S2_fiel` (lâmina 18).
