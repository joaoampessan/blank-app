import io

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# CONFIGURAÇÃO GERAL DA PÁGINA
# ============================================================
st.set_page_config(
    page_title="Análise de Dados Numéricos",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================
@st.cache_data
def carregar_csv(arquivo) -> pd.DataFrame:
    """
    Lê o arquivo CSV enviado pelo usuário.

    Primeiro tenta detectar automaticamente o separador.
    Se houver erro, tenta novamente usando a vírgula como padrão.
    """
    try:
        return pd.read_csv(arquivo, sep=None, engine="python")
    except Exception:
        arquivo.seek(0)
        return pd.read_csv(arquivo)


@st.cache_data
def carregar_xlsx(arquivo) -> pd.DataFrame:
    """
    Lê o arquivo Excel (.xlsx) enviado pelo usuário.

    Detecta automaticamente a primeira aba com dados.
    """
    try:
        return pd.read_excel(arquivo, engine="openpyxl")
    except Exception:
        arquivo.seek(0)
        return pd.read_excel(arquivo)


def colunas_numericas(df: pd.DataFrame) -> list[str]:
    """Retorna apenas os nomes das colunas numéricas do DataFrame."""
    return df.select_dtypes(include=np.number).columns.tolist()


def criar_histograma(
    serie: pd.Series,
    nome_coluna: str,
    bins: int,
    minimo: float,
    maximo: float,
    escala: str,
    normalizar: bool,
) -> go.Figure:
    """
    Cria um histograma interativo com Plotly.

    Os parâmetros permitem ajustar a distribuição visual e o eixo de escala.
    """
    dados = serie.dropna()
    dados = dados[(dados >= minimo) & (dados <= maximo)]

    bin_size = (maximo - minimo) / bins if maximo > minimo else 1
    histnorm = "probability density" if normalizar else None

    figura = go.Figure(
        data=[
            go.Histogram(
                x=dados,
                xbins=dict(start=minimo, end=maximo, size=bin_size),
                histnorm=histnorm,
                hovertemplate=(
                    "Intervalo: %{x}<br>"
                    + ("Densidade: %{y:.4f}" if normalizar else "Frequência: %{y}")
                    + "<extra></extra>"
                ),
            )
        ]
    )

    figura.update_layout(
        title=f"Histograma — {nome_coluna}",
        xaxis_title=nome_coluna,
        yaxis_title="Densidade" if normalizar else "Frequência",
        template="plotly_white",
        bargap=0.03,
        height=520,
    )

    figura.update_yaxes(type="log" if escala == "Logarítmica" else "linear")
    return figura


def criar_organograma() -> go.Figure:
    """
    Cria um organograma/fluxograma interativo com Plotly.

    O visual representa o ciclo de análise:
    coleta → processamento → visualização → interpretação.
    """
    etapas = [
        ("Coleta", "Upload e seleção dos dados"),
        ("Processamento", "Limpeza, filtros e parâmetros"),
        ("Visualização", "Histogramas e inspeção gráfica"),
        ("Interpretação", "Leitura e conclusão dos resultados"),
    ]

    xs = [0, 1, 2, 3]
    ys = [0, 0, 0, 0]

    figura = go.Figure()

    # Conecta cada etapa com uma seta, indicando a sequência do processo.
    for i in range(len(xs) - 1):
        figura.add_annotation(
            x=xs[i + 1] - 0.16,
            y=ys[i + 1],
            ax=xs[i] + 0.16,
            ay=ys[i],
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=3,
            arrowsize=1.4,
            arrowwidth=2,
        )

    figura.add_trace(
        go.Scatter(
            x=xs,
            y=ys,
            mode="markers+text",
            text=[etapa[0] for etapa in etapas],
            textposition="middle center",
            marker=dict(size=125, symbol="square"),
            customdata=[etapa[1] for etapa in etapas],
            hovertemplate="<b>%{text}</b><br>%{customdata}<extra></extra>",
        )
    )

    figura.update_layout(
        title="Fluxo de Análise de Dados",
        template="plotly_white",
        height=360,
        margin=dict(l=30, r=30, t=80, b=30),
        xaxis=dict(
            visible=False,
            range=[-0.5, 3.5],
            fixedrange=False,
        ),
        yaxis=dict(
            visible=False,
            range=[-0.75, 0.75],
            fixedrange=False,
        ),
        showlegend=False,
    )

    return figura


def figura_para_bytes(figura: go.Figure, formato: str) -> bytes | None:
    """
    Converte a figura Plotly em um arquivo PNG ou PDF.

    O uso do Kaleido permite exportação de imagens para compartilhamento.
    """
    try:
        return figura.to_image(format=formato)
    except Exception:
        return None


# ============================================================
# CABEÇALHO PRINCIPAL
# ============================================================
st.title("📊 Aplicativo de Análise de Dados Numéricos")
st.caption(
    "Faça upload de um CSV, configure histogramas dinamicamente, "
    "explore o fluxo de análise e exporte as visualizações."
)


# ============================================================
# MENU LATERAL
# ============================================================
with st.sidebar:
    st.header("Menu")
    pagina = st.radio(
        "Escolha uma seção:",
        ["Dados", "Histograma", "Fluxo de análise", "Sobre"],
    )

    st.divider()

    arquivo = st.file_uploader(
        "Envie um arquivo CSV ou Excel (.xlsx)",
        type=["csv", "xlsx"],
        help="O aplicativo identifica automaticamente as colunas numéricas e suporta CSV e Excel.",
    )


# ============================================================
# LEITURA DOS DADOS
# ============================================================
df = None
numericas = []

if arquivo is not None:
    try:
        # Detecta o tipo de arquivo pela extensão
        if arquivo.name.endswith('.xlsx'):
            df = carregar_xlsx(arquivo)
        else:
            df = carregar_csv(arquivo)
        numericas = colunas_numericas(df)
    except Exception as erro:
        st.error(f"Não foi possível ler o arquivo: {erro}")


# ============================================================
# PÁGINA: DADOS
# ============================================================
if pagina == "Dados":
    st.subheader("1. Dados carregados")

    if df is None:
        st.info("Envie um arquivo CSV no menu lateral para começar.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Linhas", f"{len(df):,}".replace(",", "."))
        c2.metric("Colunas", len(df.columns))
        c3.metric("Colunas numéricas", len(numericas))

        st.markdown("#### Pré-visualização")
        st.dataframe(df, use_container_width=True, height=420)

        if numericas:
            st.markdown("#### Resumo estatístico")
            st.dataframe(
                df[numericas].describe().T,
                use_container_width=True,
            )
        else:
            st.warning("O CSV não possui colunas numéricas detectáveis.")


# ============================================================
# PÁGINA: HISTOGRAMA
# ============================================================
elif pagina == "Histograma":
    st.subheader("2. Histograma dinâmico")

    if df is None:
        st.info("Envie um arquivo CSV no menu lateral para gerar o histograma.")
    elif not numericas:
        st.warning("Nenhuma coluna numérica foi encontrada no arquivo.")
    else:
        coluna = st.selectbox("Coluna numérica", numericas)
        serie = df[coluna].dropna()

        if serie.empty:
            st.warning("A coluna selecionada não possui valores válidos.")
        else:
            valor_min = float(serie.min())
            valor_max = float(serie.max())

            if valor_min == valor_max:
                valor_min -= 0.5
                valor_max += 0.5

            st.markdown("#### Parâmetros")

            col1, col2, col3 = st.columns(3)

            with col1:
                bins = st.slider(
                    "Número de bins",
                    min_value=5,
                    max_value=100,
                    value=20,
                    step=1,
                )

            with col2:
                escala = st.selectbox(
                    "Escala do eixo Y",
                    ["Linear", "Logarítmica"],
                )

            with col3:
                normalizar = st.toggle(
                    "Normalizar densidade",
                    value=False,
                )

            intervalo = st.slider(
                "Intervalo dos dados",
                min_value=valor_min,
                max_value=valor_max,
                value=(valor_min, valor_max),
            )

            minimo, maximo = intervalo

            histograma = criar_histograma(
                serie=serie,
                nome_coluna=coluna,
                bins=bins,
                minimo=minimo,
                maximo=maximo,
                escala=escala,
                normalizar=normalizar,
            )

            st.plotly_chart(
                histograma,
                use_container_width=True,
                config={"displaylogo": False},
            )

            filtrada = serie[(serie >= minimo) & (serie <= maximo)]
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Observações", len(filtrada))
            m2.metric("Média", f"{filtrada.mean():.3f}" if not filtrada.empty else "-")
            m3.metric("Mediana", f"{filtrada.median():.3f}" if not filtrada.empty else "-")
            m4.metric("Desvio padrão", f"{filtrada.std():.3f}" if len(filtrada) > 1 else "-")

            st.markdown("#### Exportar histograma")

            png_hist = figura_para_bytes(histograma, "png")
            pdf_hist = figura_para_bytes(histograma, "pdf")

            d1, d2 = st.columns(2)

            with d1:
                if png_hist:
                    st.download_button(
                        "⬇️ Baixar histograma em PNG",
                        data=png_hist,
                        file_name=f"histograma_{coluna}.png",
                        mime="image/png",
                        use_container_width=True,
                    )
                else:
                    st.warning("Exportação PNG indisponível. Verifique a instalação do Kaleido.")

            with d2:
                if pdf_hist:
                    st.download_button(
                        "⬇️ Baixar histograma em PDF",
                        data=pdf_hist,
                        file_name=f"histograma_{coluna}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                    )
                else:
                    st.warning("Exportação PDF indisponível. Verifique a instalação do Kaleido.")


# ============================================================
# PÁGINA: FLUXO DE ANÁLISE / ORGANOGRAMA
# ============================================================
elif pagina == "Fluxo de análise":
    st.subheader("3. Organograma interativo")

    st.write(
        "O diagrama abaixo representa o fluxo básico do processo de análise: "
        "**coleta → processamento → visualização → interpretação**."
    )

    organograma = criar_organograma()

    st.plotly_chart(
        organograma,
        use_container_width=True,
        config={"displaylogo": False},
    )

    st.markdown("#### Descrição das etapas")

    etapa1, etapa2, etapa3, etapa4 = st.columns(4)

    etapa1.info("**Coleta**\n\nEntrada dos dados por arquivo CSV.")
    etapa2.info("**Processamento**\n\nSeleção, limpeza, filtros e parâmetros.")
    etapa3.info("**Visualização**\n\nConstrução e exploração dos gráficos.")
    etapa4.info("**Interpretação**\n\nLeitura dos padrões e geração de conclusões.")

    st.markdown("#### Exportar organograma")

    png_fluxo = figura_para_bytes(organograma, "png")
    pdf_fluxo = figura_para_bytes(organograma, "pdf")

    d1, d2 = st.columns(2)

    with d1:
        if png_fluxo:
            st.download_button(
                "⬇️ Baixar organograma em PNG",
                data=png_fluxo,
                file_name="fluxo_analise.png",
                mime="image/png",
                use_container_width=True,
            )
        else:
            st.warning("Exportação PNG indisponível. Verifique a instalação do Kaleido.")

    with d2:
        if pdf_fluxo:
            st.download_button(
                "⬇️ Baixar organograma em PDF",
                data=pdf_fluxo,
                file_name="fluxo_analise.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        else:
            st.warning("Exportação PDF indisponível. Verifique a instalação do Kaleido.")


# ============================================================
# PÁGINA: SOBRE
# ============================================================
else:
    st.subheader("4. Sobre o aplicativo")

    st.markdown(
        """
        Este aplicativo foi desenvolvido em **Python + Streamlit** e utiliza:

        - **Pandas** para leitura e tratamento do CSV;
        - **NumPy** para identificação e apoio aos dados numéricos;
        - **Plotly** para histogramas e organograma interativos;
        - **Kaleido** para exportar as figuras em PNG e PDF.

        O projeto foi estruturado para ser publicado diretamente no
        **Streamlit Community Cloud**.
        """
    )

    st.success("Para executar localmente: `streamlit run app.py`")
