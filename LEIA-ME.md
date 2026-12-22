# Concursos de Prefeitura 2027

- `index.html`: funil (entrada → estado → concursos → nível → preparação → tempo → montando → plano e oferta).
  - Checkout: `const CHECKOUT` (Wiapy, R$ 9,90). Todos os botões de compra usam esse link e repassam utm_source, utm_medium, utm_campaign, utm_content, utm_term, fbclid, src, sck e angulo.
  - Ângulos do anúncio: `?angulo=estudar-demais | nivel-medio | pouco-tempo | edital-nao-saiu | prazo` (textos em `ANGULOS`).
  - Link direto: `?uf=SP&cidade=Campinas&nivel=medio`.
  - Eventos do Pixel: PageView, FunilEntrada, FunilInicio, FunilRetomou, FunilPasso (estado, concurso, nivel, prep, tempo), ViewContent, InitiateCheckout.
- `aluno-c27/`: área de alunos (link de entrega na Wiapy). Módulos do cargo: `?extra=gm` (Guarda), `pr` (Professor), `sa` (Saúde), `ad` (Administrativo).
- `aluno-c27/plano.js`: cronograma usado pelo funil (prévia) e pela área (plano completo). Natal e Ano-Novo viram descanso; última semana tem revisão por matéria; cada tópico mostra o tempo.
- `dados/`: abertos (`bruto*.txt`), previstos (`previstos.txt`) e fichas (`detalhes.txt`).
- Atualizar concursos: `python3 tools/gerar.py` (tira vencidos, junta editais repetidos, confere datas das fichas e grava nos dois index.html).
