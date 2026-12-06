import os
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="MPGO | Inteligência de Mídias Sociais - PJ Petrolina de Goiás",
    page_icon="⚖️",
    layout="wide",
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIVE_DIR = os.path.join(BASE_DIR, "infraestrutura", "evidencias", "resultados_hive")
TSV_CURATED = os.path.join(BASE_DIR, "infraestrutura", "dados", "publicacoes_hive.tsv")

COLUNAS_HIVE = [
    "id_publicacao", "fonte", "data_publicacao", "data_publicacao_estimada",
    "precisao_data", "hora_publicacao", "data_coleta", "titulo", "resumo",
    "url", "url_noticia", "categoria_original", "tema", "tema_secundario",
    "instrumento", "instrumento_original", "municipio", "municipios_mencionados",
    "referencia_local", "formato", "curtidas", "comentarios",
    "comentarios_minimo", "republicacoes", "total_interacoes",
    "aplicabilidade_local", "metodo_coleta", "evidencia", "status_recorte"
]

@st.cache_data
def carregar_hive(nome_arquivo: str) -> pd.DataFrame:
    caminho = os.path.join(HIVE_DIR, nome_arquivo)
    if not os.path.exists(caminho):
        return pd.DataFrame()
    return pd.read_csv(caminho, sep="\t", encoding="utf-8")

@st.cache_data
def carregar_detalhe_local() -> pd.DataFrame:
    if not os.path.exists(TSV_CURATED):
        return pd.DataFrame(columns=COLUNAS_HIVE)
    df = pd.read_csv(
        TSV_CURATED,
        sep="\t",
        names=COLUNAS_HIVE,
        na_values=["\\N"],
        encoding="utf-8",
    )
    return df

# Carregamento dos agregados comprovados do Apache Hive
df_q01 = carregar_hive("q01_evolucao_mensal.tsv")
df_q02 = carregar_hive("q02_temas_recorte.tsv")
df_q03 = carregar_hive("q03_curtidas_tema.tsv")
df_q04 = carregar_hive("q04_curtidas_formato.tsv")
df_q05 = carregar_hive("q05_referencias_locais.tsv")
df_q06 = carregar_hive("q06_cobertura_metricas.tsv")
df_q07 = carregar_hive("q07_instrumentos_portal.tsv")
df_q08 = carregar_hive("q08_municipios_portal.tsv")
df_q09 = carregar_hive("q09_complementar_amostra.tsv")
df_detalhe = carregar_detalhe_local()

# Barra lateral de navegação
st.sidebar.title("⚖️ MPGO | Big Data & IA")
st.sidebar.caption("Promotoria de Justiça de Petrolina de Goiás\nProjeto Integrador V-B (PUC Goiás)")

pagina = st.sidebar.radio(
    "Navegação Analítica:",
    [
        "1. Panorama Institucional",
        "2. Atuação Ministerial e Mídias Sociais",
        "3. Inteligência Aplicada à Promotoria",
    ],
)

st.sidebar.divider()
st.sidebar.info(
    "**Nota Metodológica:**\n"
    "- Camada analítica: **Apache Hive 4.0.0** sobre HDFS (90 registros: 60 Portal + 30 Instagram).\n"
    "- Amostra não probabilística por acessibilidade.\n"
    "- Divulgação e curtidas não medem produtividade ministerial nem demanda social."
)

# ==============================================================================
# PÁGINA 1: PANORAMA INSTITUCIONAL
# ==============================================================================
if pagina == "1. Panorama Institucional":
    st.title("📊 Panorama da Comunicação Institucional (MPGO)")
    st.markdown(
        "Visão consolidada das publicações coletadas no **Portal Oficial do MPGO** e no perfil institucional "
        "**@mpgo_oficial (Instagram)**, processadas via pipeline Python → HDFS → Apache Hive."
    )

    # KPIs principais (Hive)
    total_reg = int(df_q09["n"].sum()) if not df_q09.empty else 0
    total_portal = int(df_q09.loc[df_q09["fonte"] == "portal", "n"].sum()) if not df_q09.empty else 0
    total_ig = int(df_q09.loc[df_q09["fonte"] == "instagram", "n"].sum()) if not df_q09.empty else 0
    datas_confirmadas = int(df_q01["n"].sum()) if not df_q01.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total de Registros (Hive)", f"{total_reg}", "112,5% da meta revisada (80)")
    c2.metric("Portal Institucional", f"{total_portal}", "26/11 a 04/12/2026 (100% exatas)")
    c3.metric("Instagram (@mpgo_oficial)", f"{total_ig}", "3 datas exibidas + 27 estimadas")
    c4.metric("Datas Exibidas", f"{datas_confirmadas}", "60 exatas + 3 com ano inferido")

    st.divider()

    # Filtro de base de análise temática (Recorte estrito Q02 vs Amostra completa Q09)
    col_f1, col_f2 = st.columns([2, 1])
    with col_f1:
        modo_recorte = st.selectbox(
            "Selecione o critério temporal para comparação temática (HiveQL):",
            [
                "Amostra Completa (Q09 - 90 registros: 60 Portal + 30 Instagram)",
                "Recorte Estrito com Datas Exibidas (Q02 - 01/11 a 05/12/2026: 60 Portal + 3 Instagram)",
            ],
        )
    with col_f2:
        fontes_sel = st.multiselect(
            "Filtrar canal:",
            options=["portal", "instagram"],
            default=["portal", "instagram"],
        )

    df_tema_base = df_q09.copy() if "Q09" in modo_recorte else df_q02.copy()
    if fontes_sel:
        df_tema_base = df_tema_base[df_tema_base["fonte"].isin(fontes_sel)]

    col_g1, col_g2 = st.columns([3, 2])
    with col_g1:
        st.subheader("Distribuição Temática por Canal")
        if not df_tema_base.empty:
            pivot_tema = df_tema_base.pivot_table(
                index="tema", columns="fonte", values="n", fill_value=0
            )
            pivot_tema["Total"] = pivot_tema.sum(axis=1)
            pivot_tema = pivot_tema.sort_values("Total", ascending=True).drop(columns=["Total"])
            st.bar_chart(pivot_tema, horizontal=True)
        else:
            st.warning("Sem dados para os filtros selecionados.")

    with col_g2:
        st.subheader("Evolução Mensal (Q01 - Datas Exibidas)")
        if not df_q01.empty:
            df_q01_f = df_q01[df_q01["fonte"].isin(fontes_sel)] if fontes_sel else df_q01
            st.dataframe(df_q01_f, width='stretch', hide_index=True)
            st.caption(
                "⚠️ **Cobertura desigual:** O Portal concentra 60 notícias entre nov–dez/2026 com data/hora exatas. "
                "No Instagram, apenas 3 publicações exibiam data explícita (24/11, ano inferido); as demais 27 "
                "possuem data estimada separada e não compõem a Q01/Q02."
            )

# ==============================================================================
# PÁGINA 2: ATUAÇÃO MINISTERIAL E MÍDIAS SOCIAIS
# ==============================================================================
elif pagina == "2. Atuação Ministerial e Mídias Sociais":
    st.title("🏛️ Atuação Ministerial e Métricas de Mídias Sociais")

    tab_portal, tab_ig = st.tabs(["📰 Portal Institucional (Instrumentos e Municípios)", "📱 Instagram (Engajamento e Formatos)"])

    with tab_portal:
        st.subheader("Instrumentos de Atuação por Área Temática (Q07 - Portal)")
        temas_disp = ["Todos"] + sorted(df_q07["tema"].unique().tolist()) if not df_q07.empty else ["Todos"]
        tema_filtro = st.selectbox("Filtrar por tema ministerial:", temas_disp)

        df_inst = df_q07.copy()
        if tema_filtro != "Todos":
            df_inst = df_inst[df_inst["tema"] == tema_filtro]

        c_p1, c_p2 = st.columns([3, 2])
        with c_p1:
            if not df_inst.empty:
                agg_inst = df_inst.groupby("instrumento", as_index=False)["n"].sum().sort_values("n", ascending=True)
                st.bar_chart(agg_inst.set_index("instrumento")["n"], horizontal=True)
                st.dataframe(df_inst, width='stretch', hide_index=True)
        with c_p2:
            st.subheader("Municípios Principais Mencionados (Q08)")
            if not df_q08.empty:
                top_n = st.slider("Exibir Top N municípios:", 5, len(df_q08), 10)
                st.bar_chart(df_q08.head(top_n).set_index("municipio")["n"], horizontal=True)
                st.caption(f"Base: {int(df_q08['n'].sum())} notícias com município principal identificado. As demais não possuem município principal preenchido.")

    with tab_ig:
        st.subheader("Cobertura de Métricas e Desempenho por Tema e Formato (Q03, Q04, Q06)")
        if not df_q06.empty:
            row_m = df_q06.iloc[0]
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Posts Analisados", int(row_m["total_posts"]), "100% com curtidas")
            k2.metric("Total de Curtidas", f"{int(row_m['total_curtidas']):,}".replace(",", "."), f"Média: {row_m['media_geral']}")
            k3.metric("Mediana Aproximada de Curtidas", f"{row_m['mediana_geral']}", "Forte assimetria positiva")
            k4.metric("Posts com Total de Comentários Conhecido", int(row_m["com_total_comentarios"]), f"{int(row_m['com_comentarios_visiveis'])} com mínimo visível")

        st.divider()
        col_i1, col_i2 = st.columns(2)
        with col_i1:
            st.markdown("**Curtidas Médias e Medianas Aproximadas por Tema (Q03)**")
            if not df_q03.empty:
                st.bar_chart(df_q03.set_index("tema")[["media_curtidas", "mediana_curtidas"]], horizontal=True, stack=False)
                st.dataframe(df_q03, width='stretch', hide_index=True)

        with col_i2:
            st.markdown("**Curtidas Médias e Medianas Aproximadas por Formato (Q04)**")
            if not df_q04.empty:
                st.bar_chart(df_q04.set_index("formato")[["media_curtidas", "mediana_curtidas"]], stack=False)
                st.dataframe(df_q04, width='stretch', hide_index=True)

        st.warning(
            "**Ressalva analítica:** Dois posts concentram 2.331 das 3.625 curtidas (64,3%): Tribunal do Júri em Cristalina "
            "(1.334 curtidas) e Vídeo/Reel da Operação Anúncio de Troia (997 curtidas). Popularidade digital depende da idade "
            "da publicação e do alcance algorítmico, não refletindo relevância jurídica."
        )

# ==============================================================================
# PÁGINA 3: INTELIGÊNCIA APLICADA À PROMOTORIA DE PETROLINA DE GOIÁS
# ==============================================================================
elif pagina == "3. Inteligência Aplicada à Promotoria":
    st.title("🎯 Inteligência Aplicada à Promotoria de Petrolina de Goiás")

    ref_count = int(df_q05["n"].sum()) if not df_q05.empty else 0
    st.info(
        f"**Resultado Q05 (HiveQL):** Foram encontradas **{ref_count} referências locais diretas** (`referencia_local = true`) "
        "para a Comarca de Petrolina de Goiás no recorte coletado. O painel abaixo apoia o mapeamento de **boas práticas e "
        "iniciativas de outras comarcas** potencialmente replicáveis, sujeitas a exame jurídico e contextual."
    )

    if not df_detalhe.empty:
        col_s1, col_s2, col_s3 = st.columns([2, 1, 1])
        with col_s1:
            busca = st.text_input("Pesquisar por palavra-chave (título, resumo, projeto ou comarca):", "")
        with col_s2:
            tema_local = st.selectbox("Tema:", ["Todos"] + sorted(df_detalhe["tema"].dropna().unique().tolist()))
        with col_s3:
            canal_local = st.selectbox("Canal:", ["Todos", "portal", "instagram"])

        df_filtrado = df_detalhe.copy()
        if tema_local != "Todos":
            df_filtrado = df_filtrado[df_filtrado["tema"] == tema_local]
        if canal_local != "Todos":
            df_filtrado = df_filtrado[df_filtrado["fonte"] == canal_local]
        if busca.strip():
            termo = busca.strip().lower()
            mask = (
                df_filtrado["titulo"].fillna("").str.lower().str.contains(termo, regex=False)
                | df_filtrado["resumo"].fillna("").str.lower().str.contains(termo, regex=False)
                | df_filtrado["municipio"].fillna("").str.lower().str.contains(termo, regex=False)
                | df_filtrado["instrumento"].fillna("").str.lower().str.contains(termo, regex=False)
            )
            df_filtrado = df_filtrado[mask]

        st.markdown(f"**{len(df_filtrado)} publicações encontradas** na camada tratada local (`publicacoes_hive.tsv`):")

        cols_exibir = [
            "id_publicacao", "fonte", "data_publicacao", "tema", "instrumento",
            "municipio", "titulo", "resumo", "url"
        ]
        st.dataframe(
            df_filtrado[cols_exibir].astype(object).fillna("Não disponível"),
            width='stretch',
            hide_index=True,
            column_config={
                "url": st.column_config.LinkColumn("Link Original", display_text="Abrir notícia"),
                "id_publicacao": "ID",
                "fonte": "Canal",
                "data_publicacao": "Data Exibida",
                "tema": "Tema",
                "instrumento": "Instrumento",
                "municipio": "Município",
                "titulo": "Título",
                "resumo": "Resumo Analítico",
            },
        )
    else:
        st.error("Arquivo local publicacoes_hive.tsv não encontrado em infraestrutura/dados/.")
