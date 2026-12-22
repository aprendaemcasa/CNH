# Gera dados/concursos.json e embute no index.html.
# Entradas:
#   dados/bruto*.txt  -> concursos ABERTOS:  UF | município | vagas | salário até | cargos | escolaridade | inscrição até
#   dados/previstos.txt -> PREVISTOS 2027:   UF | município | cargos | status | vagas
# Uso: python3 tools/gerar.py [AAAA-MM-DD]
import json, re, sys, unicodedata, datetime, os, glob
base=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
hoje=datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv)>1 else datetime.date.today()

def sa(s): return unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()
REGRAS=[('gcm',r'guarda'),('saude',r'\bacs\b|agente comunit|endemia|enferm|saude bucal|odont'),
        ('prof',r'professor|pedagog|docente|educa|escolar|ensino|monitor|cuidador|desenvolvimento infantil|alfabetiz'),
        ('adm',r'administrativ|assistente tecnico|secretari|auxiliar de sala|fiscal')]
ESC={'F':'Fundamental','M':'Médio','T':'Técnico','S':'Superior'}

def familias(cargos):
    c=sa(cargos)
    if c.startswith('varios') or c.startswith('a definir'): return ['adm','prof','saude','gcm']
    return [k for k,r in REGRAS if re.search(r,c)]

def limpa_cidade(nome):
    orgao='Prefeitura'
    n=re.sub(r'^(Prefeitura de|Prefeitura Municipal de|Município de)\s+','',nome.strip())
    m=re.search(r'\((.*?)\)',n)
    if m:
        if 'mara' in sa(m.group(1)) and 'prefeitura' not in sa(m.group(1)): orgao='Câmara Municipal'
        n=n[:m.start()].strip()
    return n,orgao

def salario(s):
    s=s.strip()
    if not s or s in ('-','–') or 'informado' in sa(s): return ''
    if ',' in s: return s                                  # já no formato 3.796,61
    try:
        v=float(s); return f'{v:,.2f}'.replace(',','X').replace('.',',').replace('X','.')
    except ValueError: return ''

def vagas(v):
    v=v.strip()
    if not v or 'informado' in sa(v) or sa(v)=='vagas': return ''
    if sa(v) in ('cr','cadastro reserva','cadastro de reserva'): return 'Cadastro reserva'
    return v

def escolaridade(e):
    e=e.strip()
    if '/' in e or e in ESC: return ', '.join(ESC[x] for x in e.split('/') if x in ESC)
    return e

abertos=[];vistos=set()
for f in sorted(glob.glob(os.path.join(base,'dados','bruto*.txt'))):
    for ln in open(f,encoding='utf-8'):
        p=[x.strip() for x in ln.split('|')]
        if len(p)!=7 or ln.startswith('#'): continue
        uf,cid,vg,sal,cargos,esc,ate=p
        m=re.search(r'(\d{2})/(\d{2})/(\d{4})',ate)
        if not m: continue                                     # suspenso / sem data
        d=datetime.date(int(m[3]),int(m[2]),int(m[1]))
        if d<hoje: continue
        cid,orgao=limpa_cidade(cid)
        chave=(uf,sa(cid),sa(cargos),d)
        if chave in vistos: continue
        vistos.add(chave)
        varios=sa(cargos).startswith('varios')
        abertos.append({'uf':uf,'cidade':cid,'orgao':orgao,'vagas':vagas(vg),'salario':salario(sal),
            'cargos':'Vários cargos' if varios else cargos,'escolaridade':escolaridade(esc),
            'inscricoes_ate':d.isoformat(),'familias':familias(cargos)})

# fichas detalhadas (dados/detalhes.txt)
df=os.path.join(base,'dados','detalhes.txt')
fichas={}
if os.path.exists(df):
    for ln in open(df,encoding='utf-8'):
        if ln.startswith('#'): continue
        p=[x.strip() for x in ln.split('|')]
        if len(p)!=10: continue
        uf,cid,vg,banca,insc,taxa,prova,obs,site,sit=p
        fichas[(uf,sa(cid),vg)]={'banca':banca,'inscricoes':insc,'taxa':taxa,'prova':prova,'obs':obs,'site':site,'situacao':sit}
usadas=set();antes=len(abertos);ab2=[]
for c in abertos:
    k=(c['uf'],sa(c['cidade']),c['vagas'])
    f=fichas.get(k)
    if f:
        usadas.add(k)
        if f['situacao']=='sem_prova': continue
        c['ficha']={x:f[x] for x in ('banca','inscricoes','taxa','prova','obs','site') if f[x]}
    ab2.append(c)
abertos=ab2;n_sem=antes-len(ab2)
# confere a ficha contra a lista: mesma data de fim de inscrição e prova depois das inscrições
def _d(txt,ano_padrao=None):
    m=re.findall(r'(\d{2})/(\d{2})(?:/(\d{4}))?',txt or '')
    return [datetime.date(int(y or ano_padrao or 0),int(mo),int(d)) for d,mo,y in m if (y or ano_padrao)]
for c in abertos:
    f=c.get('ficha')
    if not f: continue
    fim=c['inscricoes_ate']
    ins=re.findall(r'(\d{2}/\d{2}/\d{4})',f.get('inscricoes',''))
    if ins:
        d,mo,y=ins[-1].split('/');
        if f'{y}-{mo}-{d}'!=fim: print('AVISO: fim de inscrição diferente na ficha de',c['cidade'],ins[-1],'x',fim)
    pr=re.search(r'(\d{2})/(\d{2}).*?(20\d{2})',f.get('prova',''))
    if pr and f'{pr[3]}-{pr[2]}-{pr[1]}'<=fim: print('AVISO: prova antes do fim das inscrições em',c['cidade'])
# junta editais repetidos da mesma cidade (mesmo órgão e mesmos cargos) num item só
grupos={};saida_ab=[]
for c in abertos:
    if c.get('ficha'): saida_ab.append(c);continue
    k=(c['uf'],sa(c['cidade']),c['orgao'],sa(c['cargos']))
    if k not in grupos: grupos[k]=dict(c,editais=1);saida_ab.append(grupos[k]);continue
    g=grupos[k];g['editais']+=1
    if c['inscricoes_ate']>g['inscricoes_ate']: g['inscricoes_ate']=c['inscricoes_ate']
    if g['vagas'].isdigit() and c['vagas'].isdigit(): g['vagas']=str(int(g['vagas'])+int(c['vagas']))
    elif c['vagas'] and not g['vagas']: g['vagas']=c['vagas']
    if not g['salario'] or (c['salario'] and float(c['salario'].replace('.','').replace(',','.'))>float(g['salario'].replace('.','').replace(',','.'))): g['salario']=c['salario'] or g['salario']
    g['familias']=sorted(set(g['familias'])|set(c['familias']))
    if c['escolaridade'] and c['escolaridade'] not in g['escolaridade']:
        niv=[x for x in ['Fundamental','Médio','Técnico','Superior'] if x in g['escolaridade'] or x in c['escolaridade']];g['escolaridade']=', '.join(niv)
print('editais repetidos juntados:',len(abertos)-len(saida_ab))
abertos=saida_ab
sobra=set(fichas)-usadas
if sobra: print('AVISO: fichas sem concurso correspondente:',sorted(sobra))
print(f"fichas: {len(usadas)} ligadas; {n_sem} concursos sem prova retirados")

previstos=[]
pf=os.path.join(base,'dados','previstos.txt')
for ln in open(pf,encoding='utf-8'):
    if ln.startswith('#'): continue
    p=[x.strip() for x in ln.split('|')]
    if len(p)!=5: continue
    uf,cid,cargos,status,vg=p
    cid,orgao=limpa_cidade(cid)
    previstos.append({'uf':uf,'cidade':cid,'orgao':orgao,'cargos':'A definir' if sa(cargos)=='a definir' else cargos,
        'status':status,'vagas':'' if sa(vg)=='a definir' else vg,'familias':familias(cargos)})

saida={'atualizado':hoje.isoformat(),'abertos':abertos,'previstos':previstos}
json.dump(saida,open(os.path.join(base,'dados','concursos.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
ufs=sorted({x['uf'] for x in abertos}|{x['uf'] for x in previstos})
print(f"{len(abertos)} abertos em {len({(x['uf'],x['cidade']) for x in abertos})} cidades; {len(previstos)} previstos; {len(ufs)} estados: {' '.join(ufs)}")

for idx in (os.path.join(base,'index.html'),os.path.join(base,'aluno-c27','index.html')):
  h=open(idx,encoding='utf-8').read()
  dados=json.dumps(saida,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
  h,n=re.subn(r'(<script id="dadosConcursos" type="application/json">).*?(</script>)',lambda m:m.group(1)+dados+m.group(2),h,flags=re.S)
  open(idx,'w',encoding='utf-8').write(h);print(os.path.relpath(idx,base),'atualizado' if n else 'AVISO: marcador não encontrado')
