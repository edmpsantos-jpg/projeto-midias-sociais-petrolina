
import csv, re, unicodedata, json, hashlib, argparse, statistics
from pathlib import Path
from collections import Counter
from datetime import date

# Correspondências candidatas revisadas por assunto, não por data.
PARES = {'IG005': 'MPGO_a020bfd905d95132', 'IG009': 'MPGO_18a64c81c2ce93a0', 'IG013': 'MPGO_5ada4a60d234243b', 'IG015': 'MPGO_15dbd64605d95c97', 'IG016': 'MPGO_383659f46f1ae78f', 'IG017': 'MPGO_20a50fdbd3a81648', 'IG018': 'MPGO_c6f695bda39ccc54', 'IG019': 'MPGO_54cfbb83e5ce3891', 'IG020': 'MPGO_f8a60ceeaa6f6702', 'IG021': 'MPGO_ad44837b8beb16a4', 'IG022': 'MPGO_0b7056015a67098f', 'IG023': 'MPGO_3e2711680d519b09', 'IG024': 'MPGO_27ac32e575345c72', 'IG025': 'MPGO_6a5695f1ae9cfe82', 'IG026': 'MPGO_5b56934a12c645ab', 'IG027': 'MPGO_7b86fea6a4955738', 'IG028': 'MPGO_4e5c98a04772493a'}

# Nome, tipo Hive, descrição, origem, regra.
SCHEMA = [
("id_publicacao","STRING","Identificador original","ambas","Obrigatório e único"),
("fonte","STRING","Canal de publicação","ambas","portal ou instagram"),
("data_publicacao","DATE","Data observada na fonte","ambas","Instagram: dia/mês exibidos com ano inferido; nulo se relativa"),
("data_publicacao_estimada","DATE","Data aproximada pela indicação relativa","Instagram","Não substituir data observada"),
("precisao_data","STRING","Qualidade da data","ambas","Portal: data exibida; Instagram: estimativa ou ano inferido"),
("hora_publicacao","STRING","Hora exibida","portal","HH:MM; nulo no Instagram"),
("data_coleta","DATE","Data de coleta","ambas","ISO 8601"),
("titulo","STRING","Título editorial","portal","Nulo no Instagram"),
("resumo","STRING","Síntese analítica","ambas","Portal: título; Instagram: resumo previamente elaborado"),
("url","STRING","URL da publicação no próprio canal","ambas","Nulo se não observada"),
("url_noticia","STRING","Link ao portal informado na publicação","Instagram","Não preencher com correspondência inferida"),
("categoria_original","STRING","Categoria editorial","portal","Preservada"),
("tema","STRING","Área temática padronizada","ambas","Classificação preliminar"),
("tema_secundario","STRING","Detalhe temático","ambas","Classificação preliminar"),
("instrumento","STRING","Instrumento ou modalidade de atuação","ambas","Padronização de famílias"),
("instrumento_original","STRING","Descrição original do instrumento","ambas","Preservada"),
("municipio","STRING","Município principal (primeiro indicado no Instagram)","ambas","Não é inventário exaustivo"),
("municipios_mencionados","STRING","Municípios registrados na origem","ambas","Separados por ponto e vírgula; portal apenas principal"),
("referencia_local","BOOLEAN","Menção explícita a Petrolina de Goiás no material coletado","ambas","Busca sem acentos no texto de origem"),
("formato","STRING","Formato da publicação","ambas","Notícia textual no portal; formato aparente no Instagram"),
("curtidas","BIGINT","Curtidas observadas","Instagram","Nulo se desconhecido ou não aplicável"),
("comentarios","BIGINT","Total de comentários","Instagram","Nulo se desconhecido"),
("comentarios_minimo","BIGINT","Limite inferior de comentários visíveis","Instagram","Não equivale ao total"),
("republicacoes","BIGINT","Republicações observadas","Instagram","Nulo se desconhecido"),
("total_interacoes","BIGINT","Curtidas mais comentários","Instagram","Somente se ambas métricas conhecidas"),
("aplicabilidade_local","STRING","Avaliação preliminar de aplicação local","Instagram","Não comprova necessidade local"),
("metodo_coleta","STRING","Método de obtenção","ambas","Manual"),
("evidencia","STRING","Nome da captura original","Instagram","Não inclui imagem"),
("status_recorte","STRING","Compatibilidade com recorte proposto","ambas","Observada ou estimada; não equivale a confirmação")
]
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s or '') if not unicodedata.combining(c)).lower()
def clean(s):
    return re.sub(r'\s+',' ',str(s or '')).strip() or None
def dt(s):
    return date.fromisoformat(s).isoformat() if s else None
def num(s):
    if not s: return None
    n=int(s)
    if n<0: raise ValueError('Métrica negativa')
    return n
def instrument(s):
    t=norm(s)
    for terms,label in [
      (["tribunal do juri"],"Tribunal do Júri"),
      (["cumprimento"],"Cumprimento de sentença"),
      (["recomendacao"],"Recomendação"),
      (["monitoramento de tac"],"Monitoramento de TAC"),
      (["operacao","atuacao integrada"],"Operação / atuação integrada"),
      (["acao civil publica"],"Ação civil pública"),
      (["tutela de urgencia","acao judicial","atuacao judicial"],"Atuação judicial"),
      (["recurso"],"Recurso judicial"),
      (["denuncia criminal"],"Denúncia criminal"),
      (["ato infracional"],"Representação por ato infracional"),
      (["termo de cooperacao"],"Termo de cooperação"),
      (["projeto institucional"],"Projeto institucional"),
      (["campanha"],"Campanha institucional"),
      (["palestra","orientacao a sociedade"],"Orientação à sociedade"),
      (["audiencia publica"],"Audiência pública"),
      (["comunicado administrativo"],"Comunicado administrativo"),
      (["seminario","congresso","conferencia","evento","capacitacao"],"Evento / capacitação"),
      (["grupo de trabalho","articulacao","reuniao","visita institucional"],"Articulação interinstitucional")]:
        if any(k in t for k in terms): return label
    return clean(s)
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def write(path, rows, fields):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
def main(src, out):
    out.mkdir(parents=True,exist_ok=True)
    files=[src/'instagram_mpgo.csv',src/'noticias_mpgo.csv']
    ig,po=map(read,files)
    assert len(ig)==30 and len(po)==60, 'Amostra esperada: 30 + 60'
    rows=[]
    for channel,data in [('instagram',ig),('portal',po)]:
        for x in data:
            i=channel=='instagram'
            d=dt(x['data_publicacao']); e=dt(x.get('data_publicacao_estimada'))
            m=clean(x.get('municipios_mencionados') if i else x.get('municipio_principal'))
            c=num(x.get('curtidas')); k=num(x.get('comentarios'))
            raw=' '.join(x.get(z,'') for z in ['titulo','texto','legenda'])
            tema=clean(x['tema_principal'])
            if norm(tema) in ['criminal','criminal e seguranca publica']: tema='Criminal e segurança pública'
            row=dict(id_publicacao=x['id_publicacao' if i else 'id_noticia'],fonte=channel,
              data_publicacao=d,data_publicacao_estimada=e,
              precisao_data=x.get('precisao_data') if i else 'data exibida no portal',
              hora_publicacao=clean(x.get('hora_publicacao')),data_coleta=dt(x['data_coleta']),
              titulo=clean(x.get('titulo')),resumo=clean(x['resumo'] if i else x['titulo']),
              url=clean(x.get('url')),url_noticia=clean(x.get('url_noticia')),
              categoria_original=clean(x.get('categoria_original')),tema=tema,
              tema_secundario=clean(x['tema_secundario']),instrumento=instrument(x['instrumento_atuacao']),
              instrumento_original=clean(x['instrumento_atuacao']),municipio=m.split(';')[0].strip() if m else None,
              municipios_mencionados=m,referencia_local='true' if re.search(r'\bpetrolina\s+de\s+goias\b',norm(raw)) else 'false',
              formato=clean(x.get('formato')) if i else 'Notícia textual',curtidas=c,comentarios=k,
              comentarios_minimo=num(x.get('comentarios_minimo')),republicacoes=num(x.get('republicacoes')),
              total_interacoes=c+k if c is not None and k is not None else None,
              aplicabilidade_local=clean(x.get('aplicabilidade_local')),
              metodo_coleta='Captura manual de tela' if i else x['metodo_coleta'],
              evidencia=clean(x.get('evidencia')),
              status_recorte=('estimado no recorte' if e and '2026-11-01'<=e<='2026-12-05' else
                'dia e mes exibidos; ano inferido' if i and d else
                'data exibida no recorte' if d and '2026-01-01'<=d<='2026-12-05' else 'a revisar'))
            rows.append(row)
    fields=[s[0] for s in SCHEMA]
    assert len({r['id_publicacao'] for r in rows})==90
    assert len({r['url'] for r in rows if r['fonte']=='portal'})==60
    assert all(r['tema'] and r['id_publicacao'] for r in rows)
    assert all(not (r['data_publicacao'] and r['data_publicacao_estimada']) for r in rows)
    write(out/'mpgo_integrado.csv',rows,fields)
    # TSV sem cabeçalho para LazySimpleSerDe; nulos representados por \N.
    with (out/'publicacoes_hive.tsv').open('w',encoding='utf-8',newline='') as f:
        for r in rows:
            vals=[str(r[k]) if r[k] is not None else r'\N' for k in fields]
            assert all('\t' not in v and '\n' not in v and '\r' not in v for v in vals)
            f.write('\t'.join(vals)+'\n')
    byurl={r['url']:r for r in rows if r['fonte']=='portal'}
    byid={r['id_publicacao']:r for r in rows}
    links=[]
    for r in rows:
        if r['fonte']!='instagram': continue
        target=byurl.get(r['url_noticia'])
        method='URL exata' if target else None
        if not target and r['id_publicacao'] in PARES:
            target=byid.get(PARES[r['id_publicacao']]); method='Correspondência editorial candidata'
        if target:
            links.append(dict(id_instagram=r['id_publicacao'],id_portal=target['id_publicacao'],
              metodo=method,status='link fornecido na origem' if method=='URL exata' else 'revisao humana pendente',
              resumo_instagram=r['resumo'],titulo_portal=target['titulo'],url_portal=target['url']))
    write(out/'correspondencias_fontes.csv',links,['id_instagram','id_portal','metodo','status','resumo_instagram','titulo_portal','url_portal'])
    write(out/'dicionario_dados_integrado.csv',[dict(zip(['campo','tipo_hive','descricao','origem','regra'],s)) for s in SCHEMA],['campo','tipo_hive','descricao','origem','regra'])
    pdict={
      'id_noticia':('STRING','Identificador único da notícia'), 'fonte':('STRING','Canal de origem'),
      'data_publicacao':('DATE','Data exibida'), 'hora_publicacao':('STRING','Hora exibida HH:MM'),
      'titulo':('STRING','Título original'), 'resumo':('STRING','Resumo preliminar'),
      'texto':('STRING','Texto copiado; restrito à camada bruta'), 'url':('STRING','URL individual'),
      'tags':('STRING','Tags quando disponíveis'), 'categoria_original':('STRING','Categoria editorial MPGO'),
      'tema_principal':('STRING','Classificação analítica preliminar'), 'tema_secundario':('STRING','Subtema preliminar'),
      'instrumento_atuacao':('STRING','Modalidade de atuação identificada'), 'municipio_principal':('STRING','Município principal não exaustivo'),
      'referencia_local':('BOOLEAN','Menção explícita a Petrolina de Goiás'), 'data_coleta':('DATE','Data de coleta'),
      'metodo_coleta':('STRING','Método de obtenção'), 'observacoes':('STRING','Limitações registradas')}
    write(out/'dicionario_dados_portal.csv',[dict(campo=k,tipo_hive=v[0],descricao=v[1],nulos=sum(not x[k] for x in po),regra='Preservar ausência; não inventar valores') for k,v in pdict.items()],['campo','tipo_hive','descricao','nulos','regra'])
    ddl="CREATE DATABASE IF NOT EXISTS mpgo;\nUSE mpgo;\nCREATE EXTERNAL TABLE IF NOT EXISTS publicacoes (\n"+",\n".join("  "+k+" "+t for k,t,*_ in SCHEMA)+"\n)\nROW FORMAT DELIMITED FIELDS TERMINATED BY '\\t'\nSTORED AS TEXTFILE\nLOCATION '/mpgo/curated/publicacoes'\nTBLPROPERTIES ('serialization.null.format'='\\\\N');\n"
    (out/'criar_tabelas.hql').write_text(ddl,encoding='utf-8')
    metrics=[r['curtidas'] for r in rows if r['curtidas'] is not None]
    report=dict(registros=len(rows),campos=len(fields),por_fonte=dict(Counter(r['fonte'] for r in rows)),
       temas=dict(Counter(r['tema'] for r in rows)),datas_observadas=sum(bool(r['data_publicacao']) for r in rows),
       datas_estimadas=sum(bool(r['data_publicacao_estimada']) for r in rows),curtidas_total=sum(metrics),
       curtidas_media=statistics.mean(metrics),curtidas_mediana=statistics.median(metrics),
       referencias_locais=sum(r['referencia_local']=='true' for r in rows),
       nulos={k:sum(r[k] is None for r in rows) for k in fields},
       correspondencias=dict(Counter(r['metodo'] for r in links)),sem_correspondencia=30-len(links),
       ids_duplicados=0,urls_portal_duplicadas=0,
       hashes_entrada={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
       hashes_saida={n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in ['mpgo_integrado.csv','publicacoes_hive.tsv','correspondencias_fontes.csv']},
       ressalvas=['Sem execução HDFS/Hive','Texto integral e legendas excluídos da camada analítica por minimização; revisão humana de dados pessoais ainda necessária','Ano inferido em três datas Instagram; 27 estimativas separadas','Correspondências editoriais não confirmadas por URL','Recorte revisado a formalizar'])
    assert len(read(out/'mpgo_integrado.csv'))==90
    assert all(len(line.split('\t'))==len(fields) for line in (out/'publicacoes_hive.tsv').read_text().splitlines())
    (out/'relatorio_qualidade.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--entrada',type=Path,default=Path('.')); a.add_argument('--saida',type=Path,default=Path('saida'))
    args=a.parse_args(); main(args.entrada,args.saida)
