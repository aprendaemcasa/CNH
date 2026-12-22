# Concursos de Prefeitura 2027

- `index.html`: funil (estado → concursos → nível → preparação → tempo → plano e venda).
- `aluno-c27/`: área de alunos (link de entrega dos produtos na Wiapy). Módulos extras: `aluno-c27/?extra=gm` (Guarda), `pr` (Professor), `sa` (Saúde), `ad` (Administrativo).
- `dados/`: listas de concursos abertos (`bruto*.txt`), previstos (`previstos.txt`) e fichas (`detalhes.txt`).
- Atualizar concursos: `python3 tools/gerar.py` (tira vencidos e grava nos dois index.html).
- Checkout: no `index.html`, preencha `const CHECKOUTS={fund:'',medio:'',sup:''}` com os links da Wiapy.
