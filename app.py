import streamlit as st

from ui_theme import aplicar_estilo, injetar_js_interativo

st.set_page_config(
    page_title="Mestre Digitalizador",
    page_icon="✍️",
    layout="wide",
)

aplicar_estilo()
injetar_js_interativo()

paginas_privadas = [
    st.Page("paginas/pagina1.py", title="Transformação", icon="✍️", default=True),
    st.Page("paginas/pagina3.py", title="Histórico", icon="📜"),
]

if st.user.is_logged_in:
    paginas = {
        "Páginas": paginas_privadas,
    }
    pg = st.navigation(paginas)
    pg.run()

else:
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-badge">✨ Powered by Gemini 3.5 Flash-Lite</div>
            <h1 class="hero-title">Mestre Digitalizador</h1>
            <p class="hero-subtitle">
                Bem-vindo ao seu escrivão especializado! Transforme anotações manuscritas com fórmulas
                matemáticas em código <strong>LaTeX</strong> e <strong>Markdown</strong> com fidelidade total.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="feature-grid">
            <div class="feature-card">
                <div class="feature-icon">📐</div>
                <h4>LaTeX Pronto para Compilar</h4>
                <p>Gera documentos completos com pacotes matemáticos, integrais, matrizes e frações fiéis ao manuscrito.</p>
            </div>
            <div class="feature-card">
                <div class="feature-icon">📝</div>
                <h4>Markdown com Equações</h4>
                <p>Ideal para Notion, Obsidian, GitHub e relatórios rápidos com suporte nativo a KaTeX e MathJax.</p>
            </div>
            <div class="feature-card">
                <div class="feature-icon">☁️</div>
                <h4>Histórico na Nuvem</h4>
                <p>Todas as suas digitalizações ficam salvas com segurança no seu histórico para consultar quando quiser.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_img, col_login = st.columns([1.15, 1], gap="large")

    with col_img:
        st.image(
            "paginas/arquivos/Generated Image September 01, 2025 - 6_06PM.jpeg",
            width="stretch",
        )

    with col_login:
        st.markdown(
            """
            <div class="section-card">
                <h3 class="section-title">Faça login para começar</h3>
                <p class="section-caption">
                    Entre com sua conta Google para digitalizar suas anotações e acompanhar seus códigos em LaTeX.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            "Login com Google",
            type="primary",
            width="stretch",
            icon=":material/login:",
        ):
            st.login()

        with open("termos_e_privacidade.md", "r", encoding="utf-8") as file:
            termos_content = file.read()

        with st.popover(
            "Ao fazer login, você concorda com nossos Termos de Uso e Política de Privacidade",
            width="stretch",
        ):
            st.markdown(termos_content, unsafe_allow_html=True)
