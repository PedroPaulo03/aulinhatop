import base64
from datetime import datetime
import streamlit as st

from funcoes import conectar_firebase
from ui_theme import botao_copiar_js


def _formatar_doc_id(doc_id: str) -> tuple[datetime | None, str]:
    for fmt in ("%Y%m%d%H%M%S%f", "%Y%m%d%H%M%S"):
        try:
            dt = datetime.strptime(doc_id, fmt)
            return dt, dt.strftime("%d/%m/%Y às %H:%M:%S")
        except ValueError:
            continue
    return None, doc_id


st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-badge">📜 Histórico na Nuvem</div>
        <h1 class="hero-title">Suas digitalizações salvas</h1>
        <p class="hero-subtitle">
            Consulte imagens anteriores, visualize fórmulas renderizadas e copie ou baixe
            seus códigos em LaTeX e Markdown a qualquer momento.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.user and st.user.is_logged_in:
    db = conectar_firebase()
    colecao = "usuarios2"
    referencia = db.collection(colecao).document(st.user.email).collection("saidas")
    saidas = list(referencia.stream())

    if saidas:
        itens = []
        for doc in saidas:
            dados = doc.to_dict() or {}
            dt, legivel = _formatar_doc_id(doc.id)
            nome_arq = dados.get("nome_arquivo")
            rotulo = f"📅 {legivel}" + (f" — {nome_arq}" if nome_arq else "")
            itens.append(
                {
                    "id": doc.id,
                    "dt": dt or datetime.min,
                    "rotulo": rotulo,
                    "dados": dados,
                }
            )

        # Mais recentes primeiro
        itens.sort(key=lambda x: x["dt"], reverse=True)

        selecionado = st.selectbox(
            "Selecione uma digitalização para visualizar",
            options=itens,
            format_func=lambda item: item["rotulo"],
        )

        if selecionado:
            documento = selecionado["dados"]
            modelo_reg = documento.get("modelo", "Não informado")
            codigo_latex = documento.get("saida_latex", "")
            codigo_markdown = documento.get("saida_markdown", "")
            imagem_base64 = documento.get("imagem")

            st.markdown(
                f"""
                <div class="stat-grid">
                    <div class="stat-card">
                        <div class="stat-label">Total no histórico</div>
                        <div class="stat-value">{len(itens)}</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Modelo utilizado</div>
                        <div class="stat-value" style="font-size: 0.98rem;">{modelo_reg}</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Tamanho LaTeX</div>
                        <div class="stat-value">{len(codigo_latex):,} chars</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            col_img, col_cod = st.columns([1, 1.35], gap="large")

            with col_img:
                st.markdown("#### 🖼️ Imagem Original")
                if imagem_base64:
                    try:
                        imagem_bytes = base64.b64decode(imagem_base64)
                        st.image(imagem_bytes, caption="Imagem enviada", width="stretch")
                    except Exception as e:
                        st.error(f"Erro ao decodificar a imagem: {e}")
                else:
                    st.info("Nenhuma imagem salva para este registro.")

            with col_cod:
                tab_prev, tab_tex, tab_md = st.tabs(
                    ["👁️ Renderizado", "📐 LaTeX", "📝 Markdown"]
                )

                with tab_prev:
                    if codigo_markdown:
                        st.markdown('<div class="section-card">', unsafe_allow_html=True)
                        st.markdown(codigo_markdown)
                        st.markdown("</div>", unsafe_allow_html=True)
                    else:
                        st.info("Conteúdo Markdown não encontrado.")

                with tab_tex:
                    c1, c2 = st.columns(2)
                    with c1:
                        botao_copiar_js(
                            codigo_latex,
                            label="Copiar LaTeX",
                            btn_id=f"hist_tex_{selecionado['id']}",
                        )
                    with c2:
                        st.download_button(
                            label="Baixar .tex",
                            data=codigo_latex,
                            file_name=f"digitalizacao_{selecionado['id']}.tex",
                            mime="application/x-tex",
                            width="stretch",
                            key=f"dl_tex_{selecionado['id']}",
                            icon=":material/download:",
                        )
                    st.code(codigo_latex or "Não encontrado", language="latex", line_numbers=True, height=340)

                with tab_md:
                    c1, c2 = st.columns(2)
                    with c1:
                        botao_copiar_js(
                            codigo_markdown,
                            label="Copiar Markdown",
                            btn_id=f"hist_md_{selecionado['id']}",
                        )
                    with c2:
                        st.download_button(
                            label="Baixar .md",
                            data=codigo_markdown,
                            file_name=f"digitalizacao_{selecionado['id']}.md",
                            mime="text/markdown",
                            width="stretch",
                            key=f"dl_md_{selecionado['id']}",
                            icon=":material/download:",
                        )
                    st.code(codigo_markdown or "Não encontrado", language="markdown", line_numbers=True, height=340)
    else:
        st.markdown(
            """
            <div class="section-card" style="text-align: center; padding: 2.2rem;">
                <p style="font-size: 1.6rem; margin: 0 0 0.4rem 0;">🗂️</p>
                <p class="section-title">Seu histórico ainda está vazio</p>
                <p class="section-caption">
                    Vá até a aba <strong>Transformação</strong>, envie uma imagem e clique em processar
                    para ver suas digitalizações salvas aqui.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
else:
    st.warning("Por favor, faça login para visualizar seu histórico.")
