import json
import streamlit as st
import streamlit.components.v1 as components


def aplicar_estilo() -> None:
    """Injeta CSS moderno, tipografia e animações em toda a aplicação."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

        :root {
            --brand-900: #0F172A;
            --brand-700: #1E3A8A;
            --brand-600: #2563EB;
            --brand-500: #4F46E5;
            --brand-100: #EEF2FF;
            --surface: #FFFFFF;
            --surface-muted: #F8FAFC;
            --border-subtle: rgba(15, 23, 42, 0.08);
            --text-primary: #0F172A;
            --text-secondary: #475569;
            --shadow-sm: 0 2px 8px rgba(15, 23, 42, 0.05);
            --shadow-md: 0 10px 28px rgba(37, 99, 235, 0.10);
            --shadow-lg: 0 20px 48px rgba(15, 23, 42, 0.14);
            --radius-md: 14px;
            --radius-lg: 20px;
        }

        /* Tipografia global */
        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
            color: var(--text-primary);
        }

        code, pre, .stCode, .stCodeBlock {
            font-family: 'JetBrains Mono', monospace !important;
        }

        /* Fundo sutil com brilho ambiente no topo */
        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(900px 420px at 12% -8%, rgba(37, 99, 235, 0.10), transparent 60%),
                radial-gradient(700px 360px at 92% 0%, rgba(79, 70, 229, 0.08), transparent 55%),
                var(--surface-muted);
        }

        /* Container principal com respiro */
        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 3rem !important;
            max-width: 1280px !important;
        }

        /* Animações */
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(14px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        @keyframes pulseGlow {
            0%, 100% { box-shadow: 0 0 0 0 rgba(37, 99, 235, 0.28); }
            50% { box-shadow: 0 0 0 8px rgba(37, 99, 235, 0); }
        }

        /* Hero Banner */
        .hero-banner {
            position: relative;
            overflow: hidden;
            background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #4338CA 100%);
            border-radius: var(--radius-lg);
            padding: 2.25rem 2.5rem;
            margin-bottom: 1.75rem;
            color: #FFFFFF;
            box-shadow: var(--shadow-lg);
            animation: fadeInUp 0.45s ease-out;
        }

        .hero-banner::before {
            content: "";
            position: absolute;
            top: -40%;
            right: -10%;
            width: 380px;
            height: 380px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(96, 165, 250, 0.28) 0%, transparent 70%);
            pointer-events: none;
        }

        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.22);
            backdrop-filter: blur(8px);
            color: #E0E7FF;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.03em;
            text-transform: uppercase;
            padding: 0.35rem 0.85rem;
            border-radius: 999px;
            margin-bottom: 1rem;
        }

        .hero-title {
            font-size: clamp(1.75rem, 3vw, 2.5rem);
            font-weight: 800;
            line-height: 1.15;
            margin: 0 0 0.65rem 0;
            color: #FFFFFF !important;
            letter-spacing: -0.02em;
        }

        .hero-subtitle {
            font-size: 1.02rem;
            line-height: 1.6;
            color: rgba(226, 232, 240, 0.92);
            max-width: 720px;
            margin: 0;
        }

        /* Grid de features (Landing Page) */
        .feature-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
            gap: 1.1rem;
            margin: 1.5rem 0 2rem 0;
            animation: fadeInUp 0.55s ease-out;
        }

        .feature-card {
            background: var(--surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 1.35rem 1.4rem;
            box-shadow: var(--shadow-sm);
            transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
        }

        .feature-card:hover {
            transform: translateY(-4px);
            box-shadow: var(--shadow-md);
            border-color: rgba(37, 99, 235, 0.28);
        }

        .feature-icon {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 42px;
            height: 42px;
            border-radius: 12px;
            background: var(--brand-100);
            color: var(--brand-600);
            font-size: 1.25rem;
            margin-bottom: 0.85rem;
        }

        .feature-card h4 {
            margin: 0 0 0.4rem 0;
            font-size: 1.02rem;
            font-weight: 700;
            color: var(--text-primary);
        }

        .feature-card p {
            margin: 0;
            font-size: 0.9rem;
            line-height: 1.5;
            color: var(--text-secondary);
        }

        /* Cards de métricas */
        .stat-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 0.9rem;
            margin: 1rem 0 1.4rem 0;
            animation: fadeInUp 0.4s ease-out;
        }

        .stat-card {
            background: var(--surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 1rem 1.15rem;
            box-shadow: var(--shadow-sm);
        }

        .stat-label {
            font-size: 0.76rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--text-secondary);
            margin-bottom: 0.3rem;
        }

        .stat-value {
            font-size: 1.35rem;
            font-weight: 800;
            color: var(--brand-700);
            line-height: 1.2;
        }

        /* Cartão de seção */
        .section-card {
            background: var(--surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 1.25rem 1.4rem;
            box-shadow: var(--shadow-sm);
            margin-bottom: 1rem;
        }

        .section-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: var(--text-primary);
            margin: 0 0 0.35rem 0;
        }

        .section-caption {
            font-size: 0.88rem;
            color: var(--text-secondary);
            margin: 0;
        }

        /* Sidebar estilizada */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #FFFFFF 0%, #F1F5FF 100%) !important;
            border-right: 1px solid var(--border-subtle);
        }

        .sidebar-user-card {
            background: #FFFFFF;
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 0.95rem 1rem;
            margin-bottom: 1rem;
            box-shadow: var(--shadow-sm);
        }

        .sidebar-user-name {
            font-weight: 700;
            font-size: 0.95rem;
            color: var(--text-primary);
            margin: 0;
            word-break: break-word;
        }

        .sidebar-user-email {
            font-size: 0.78rem;
            color: var(--text-secondary);
            margin: 0.15rem 0 0 0;
            word-break: break-all;
        }

        .quota-pill {
            display: inline-block;
            background: var(--brand-100);
            color: var(--brand-700);
            font-size: 0.74rem;
            font-weight: 600;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            margin-top: 0.35rem;
        }

        /* Dropzone do File Uploader */
        [data-testid="stFileUploaderDropzone"] {
            background: rgba(255, 255, 255, 0.9) !important;
            border: 2px dashed rgba(37, 99, 235, 0.35) !important;
            border-radius: var(--radius-md) !important;
            padding: 1.6rem 1.2rem !important;
            transition: all 0.2s ease !important;
        }

        [data-testid="stFileUploaderDropzone"]:hover {
            border-color: var(--brand-600) !important;
            background: #F5F8FF !important;
            box-shadow: 0 6px 20px rgba(37, 99, 235, 0.08) !important;
        }

        /* Botões primários */
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #2563EB 0%, #4F46E5 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 12px !important;
            font-weight: 600 !important;
            padding: 0.65rem 1.25rem !important;
            box-shadow: 0 6px 18px rgba(37, 99, 235, 0.25) !important;
            transition: transform 0.18s ease, box-shadow 0.18s ease !important;
        }

        .stButton > button[kind="primary"]:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 10px 24px rgba(37, 99, 235, 0.35) !important;
        }

        /* Botões secundários e de download */
        .stButton > button[kind="secondary"],
        .stDownloadButton > button {
            background: #FFFFFF !important;
            color: var(--brand-700) !important;
            border: 1.5px solid rgba(37, 99, 235, 0.28) !important;
            border-radius: 12px !important;
            font-weight: 600 !important;
            padding: 0.55rem 1.1rem !important;
            transition: all 0.18s ease !important;
        }

        .stButton > button[kind="secondary"]:hover,
        .stDownloadButton > button:hover {
            background: var(--brand-100) !important;
            border-color: var(--brand-600) !important;
            transform: translateY(-1px) !important;
        }

        /* Abas estilizadas */
        .stTabs [data-baseweb="tab-list"] {
            gap: 0.5rem;
            background: #FFFFFF;
            padding: 0.35rem;
            border-radius: 14px;
            border: 1px solid var(--border-subtle);
            box-shadow: var(--shadow-sm);
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 10px !important;
            padding: 0.5rem 1.1rem !important;
            font-weight: 600 !important;
            color: var(--text-secondary) !important;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #2563EB 0%, #4F46E5 100%) !important;
            color: #FFFFFF !important;
        }

        .stTabs [data-baseweb="tab-highlight"] {
            display: none !important;
        }

        /* Blocos de código */
        [data-testid="stCode"] {
            border-radius: 14px !important;
            border: 1px solid var(--border-subtle) !important;
            box-shadow: var(--shadow-sm) !important;
            overflow: hidden !important;
        }

        /* Imagens com bordas suaves */
        [data-testid="stImage"] img {
            border-radius: 14px !important;
            border: 1px solid var(--border-subtle);
            box-shadow: var(--shadow-sm);
        }

        /* Esconde rodapé padrão do Streamlit */
        footer {
            visibility: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def injetar_js_interativo() -> None:
    """
    Injeta melhorias interativas em JavaScript na janela principal:
    - Atalho Ctrl+Enter / Cmd+Enter para acionar o botão principal de processamento.
    - Suavização de rolagem.
    """
    components.html(
        """
        <script>
        (function() {
            const doc = window.parent.document;
            if (!doc || doc.documentElement.dataset.mdJsLoaded === "true") return;
            doc.documentElement.dataset.mdJsLoaded = "true";

            // Habilita rolagem suave na página principal
            doc.documentElement.style.scrollBehavior = "smooth";

            // Atalho Ctrl+Enter / Cmd+Enter para clicar no botão primário de processamento
            doc.addEventListener("keydown", function(e) {
                if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
                    const buttons = Array.from(doc.querySelectorAll('button[kind="primary"]'));
                    const target = buttons.find(b =>
                        b.innerText && b.innerText.toLowerCase().includes("processar")
                    );
                    if (target && !target.disabled) {
                        e.preventDefault();
                        target.click();
                    }
                }
            });
        })();
        </script>
        """,
        height=0,
    )


def botao_copiar_js(texto: str, label: str = "Copiar código", btn_id: str = "copy_btn") -> None:
    """
    Renderiza um botão HTML/CSS/JS interativo que copia o conteúdo com um clique
    e exibe feedback visual animado.
    """
    texto_json = json.dumps(texto)
    label_json = json.dumps(label)
    safe_id = "".join(c for c in btn_id if c.isalnum() or c == "_")

    components.html(
        f"""
        <div style="margin: 0; padding: 2px 0;">
            <button id="{safe_id}" type="button" style="
                width: 100%;
                display: inline-flex;
                align-items: center;
                justify-content: center;
                gap: 8px;
                padding: 10px 16px;
                border-radius: 12px;
                border: 1.5px solid rgba(37, 99, 235, 0.30);
                background: #FFFFFF;
                color: #1E3A8A;
                font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.2s ease;
                box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
            "
            onmouseover="if(!this.dataset.copied){{this.style.background='#EEF2FF';this.style.borderColor='#2563EB';this.style.transform='translateY(-1px)';}}"
            onmouseout="if(!this.dataset.copied){{this.style.background='#FFFFFF';this.style.borderColor='rgba(37, 99, 235, 0.30)';this.style.transform='translateY(0)';}}"
            >
                <span id="{safe_id}_icon">📋</span>
                <span id="{safe_id}_text">{label}</span>
            </button>
        </div>

        <script>
        (function() {{
            const btn = document.getElementById("{safe_id}");
            const icon = document.getElementById("{safe_id}_icon");
            const txt = document.getElementById("{safe_id}_text");
            const content = {texto_json};
            const originalLabel = {label_json};

            async function copyText(str) {{
                if (navigator.clipboard && window.isSecureContext) {{
                    await navigator.clipboard.writeText(str);
                    return;
                }}
                const ta = document.createElement("textarea");
                ta.value = str;
                ta.style.position = "fixed";
                ta.style.left = "-9999px";
                document.body.appendChild(ta);
                ta.focus();
                ta.select();
                document.execCommand("copy");
                document.body.removeChild(ta);
            }}

            btn.addEventListener("click", async () => {{
                try {{
                    await copyText(content);
                    btn.dataset.copied = "true";
                    btn.style.background = "linear-gradient(135deg, #059669 0%, #10B981 100%)";
                    btn.style.borderColor = "#059669";
                    btn.style.color = "#FFFFFF";
                    icon.textContent = "✅";
                    txt.textContent = "Copiado!";
                    setTimeout(() => {{
                        delete btn.dataset.copied;
                        btn.style.background = "#FFFFFF";
                        btn.style.borderColor = "rgba(37, 99, 235, 0.30)";
                        btn.style.color = "#1E3A8A";
                        icon.textContent = "📋";
                        txt.textContent = originalLabel;
                    }}, 2200);
                }} catch (err) {{
                    icon.textContent = "⚠️";
                    txt.textContent = "Não foi possível copiar";
                }}
            }});
        }})();
        </script>
        """,
        height=52,
    )
