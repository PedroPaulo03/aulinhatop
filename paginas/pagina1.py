import re
import streamlit as st

from funcoes import MODELO_PADRAO, gerar_estruturado, salvar_saidas
from ui_theme import botao_copiar_js


def _contar_equacoes(texto_md: str) -> int:
    blocos = re.findall(r"\$\$.*?\$\$", texto_md, flags=re.DOTALL)
    sem_blocos = re.sub(r"\$\$.*?\$\$", "", texto_md, flags=re.DOTALL)
    inlines = re.findall(r"\$[^$\n]+?\$", sem_blocos)
    return len(blocos) + len(inlines)


st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-badge">✍️ Gemini 3.5 Flash-Lite</div>
        <h1 class="hero-title">Transforme seus textos escritos em formato LaTeX</h1>
        <p class="hero-subtitle">
            Pensado para monitores, professores, alunos e pesquisadores: envie fotos de anotações
            feitas à mão no papel, quadro ou tablet com fórmulas matemáticas e receba o código pronto.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

for chave, valor_padrao in {
    "resultado_latex": "",
    "resultado_markdown": "",
    "resultado_paginas": 0,
}.items():
    if chave not in st.session_state:
        st.session_state[chave] = valor_padrao

imagens_carregadas = st.file_uploader(
    "Selecione uma ou mais imagens (.png, .jpeg, .jpg)",
    type=["png", "jpeg", "jpg"],
    accept_multiple_files=True,
)

if not imagens_carregadas:
    st.markdown(
        """
        <div class="section-card" style="text-align: center; padding: 2rem;">
            <p style="font-size: 1.5rem; margin: 0 0 0.4rem 0;">📄</p>
            <p class="section-title">Por favor, carregue uma imagem para começar</p>
            <p class="section-caption">
                Dica: depois de enviar, você também pode usar <strong>Ctrl + Enter</strong> para processar.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    col1, col2 = st.columns([1.1, 1], gap="large")

    with col1:
        st.subheader("🖼️ Pré-visualização da imagem")
        imagem_visualizada = st.selectbox(
            label="Selecione a imagem para pré-visualização",
            format_func=lambda img: img.name if img else "Arquivo desconhecido",
            options=imagens_carregadas,
            index=0,
            label_visibility="hidden",
        )
        if imagem_visualizada is not None:
            st.image(
                imagem_visualizada.getvalue(),
                caption=imagem_visualizada.name,
                width="stretch",
            )

    with col2:
        st.subheader("⚡ Gerar Códigos")
        st.markdown(
            f"""
            <div class="section-card">
                <p class="section-title">{len(imagens_carregadas)} imagem(ns) pronta(s) para conversão</p>
                <p class="section-caption">
                    O código em LaTeX e Markdown será gerado e salvo automaticamente no seu histórico.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            "Processar Imagem e Gerar Códigos",
            key="process_button",
            type="primary",
            width="stretch",
            icon=":material/auto_awesome:",
        ):
            saidas_latex_acumuladas = []
            saidas_markdown_acumuladas = []
            resultados_para_salvar = []

            progresso = st.progress(0, text="Iniciando digitalização...")
            total = len(imagens_carregadas)

            for i, img in enumerate(imagens_carregadas):
                file_bytes = img.getvalue()
                if not file_bytes:
                    st.warning(f"Nenhum arquivo válido encontrado em '{img.name}'.")
                    continue

                progresso.progress(
                    i / total,
                    text=f"Convertendo texto da página {i + 1} de {total} ({img.name})...",
                )
                try:
                    md_unico, latex_unico = gerar_estruturado(
                        file_bytes,
                        type=img.type or "image/png",
                        modelo=MODELO_PADRAO,
                    )
                    saidas_markdown_acumuladas.append(md_unico)
                    saidas_latex_acumuladas.append(latex_unico)
                    resultados_para_salvar.append(
                        {
                            "imagem_bytes": file_bytes,
                            "saida_markdown": md_unico,
                            "saida_latex": latex_unico,
                            "nome_arquivo": img.name,
                        }
                    )
                except Exception as e:
                    st.error(f"Erro ao processar a imagem '{img.name}': {e}")

            progresso.progress(1.0, text="Conversão concluída!")

            if resultados_para_salvar:
                st.session_state["resultado_markdown"] = "\n\n---\n\n".join(
                    saidas_markdown_acumuladas
                )
                st.session_state["resultado_latex"] = "\n\n% --- Próxima Página ---\n\n".join(
                    saidas_latex_acumuladas
                )
                st.session_state["resultado_paginas"] = len(resultados_para_salvar)

                if hasattr(st, "user") and st.user.is_logged_in:
                    with st.spinner("Salvando resultados no histórico do Firebase..."):
                        for res in resultados_para_salvar:
                            salvar_saidas(
                                markdown=res["saida_markdown"],
                                latex=res["saida_latex"],
                                markdown_estruturado=res["saida_markdown"],
                                latex_estruturado=res["saida_latex"],
                                imagem_bytes=res["imagem_bytes"],
                                modelo=MODELO_PADRAO,
                                nome_arquivo=res["nome_arquivo"],
                            )
                    st.toast("Resultados salvos com sucesso no seu histórico!", icon="✅")

md_final = st.session_state.get("resultado_markdown", "")
latex_final = st.session_state.get("resultado_latex", "")

if md_final or latex_final:
    st.divider()

    qtd_paginas = st.session_state.get("resultado_paginas", 1)
    qtd_equacoes = _contar_equacoes(md_final)
    qtd_chars = len(latex_final or md_final)

    st.markdown(
        f"""
        <div class="stat-grid">
            <div class="stat-card">
                <div class="stat-label">Páginas</div>
                <div class="stat-value">{qtd_paginas}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Equações</div>
                <div class="stat-value">{qtd_equacoes}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Caracteres</div>
                <div class="stat-value">{qtd_chars:,}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_preview, tab_latex, tab_md = st.tabs(
        ["👁️ Visualização Renderizada", "📐 Código LaTeX (.tex)", "📝 Código Markdown (.md)"]
    )

    with tab_preview:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown(md_final)
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_latex:
        c_copy, c_down = st.columns(2)
        with c_copy:
            botao_copiar_js(latex_final, label="Copiar código LaTeX", btn_id="copy_latex_main")
        with c_down:
            st.download_button(
                label="Baixar código LaTeX",
                data=latex_final,
                file_name="relatorio.tex",
                mime="application/x-tex",
                width="stretch",
                key="download_latex",
                icon=":material/download:",
            )
        st.code(latex_final, language="latex", line_numbers=True, height=360)

    with tab_md:
        c_copy, c_down = st.columns(2)
        with c_copy:
            botao_copiar_js(md_final, label="Copiar código Markdown", btn_id="copy_md_main")
        with c_down:
            st.download_button(
                label="Baixar código Markdown",
                data=md_final,
                file_name="texto.md",
                mime="text/markdown",
                width="stretch",
                key="download_markdown",
                icon=":material/download:",
            )
        st.code(md_final, language="markdown", line_numbers=True, height=360)
