import base64
import json
import logging
import random
import smtplib
import ssl
import time
from datetime import datetime
from email.message import EmailMessage
from email.utils import formataddr

import firebase_admin
import streamlit as st
from firebase_admin import credentials, firestore
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# ==============================================================================
# Configuração do Modelo Gemini
# ==============================================================================
MODELO_PADRAO = "gemini-3.5-flash-lite"
MODELO_FALLBACK = "gemini-3.1-flash-lite"


class ResultadoDigitalizacao(BaseModel):
    markdown: str = Field(
        description=(
            "Transcrição completa em Markdown limpo com fórmulas matemáticas "
            "inline ($...$) e em bloco ($$...$$), preservando parágrafos e estrutura."
        )
    )
    latex: str = Field(
        description=(
            "Documento LaTeX completo e compilável (incluindo \\documentclass{article}, "
            "pacotes essenciais como amsmath, amssymb e babel/inputenc, e o conteúdo fiel)."
        )
    )


@st.cache_resource
def get_gemini_client() -> genai.Client:
    return genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


def _eh_erro_transitorio(erro: Exception) -> bool:
    codigo = getattr(erro, "code", None)
    if codigo in (500, 502, 503, 504):
        return True
    msg = str(erro).upper()
    return any(
        termo in msg
        for termo in ("503", "UNAVAILABLE", "OVERLOADED", "500", "INTERNAL", "504", "DEADLINE_EXCEEDED")
    )


def _tratar_erro_gemini(erro: Exception) -> RuntimeError:
    msg = str(erro)
    if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
        return RuntimeError(
            "Limite de requisições do plano gratuito atingido (erro 429 — 20 req/dia no Gemini 4 Hydrogen). "
            "Aguarde a renovação da cota ou tente novamente em instantes."
        )
    if "503" in msg or "UNAVAILABLE" in msg.upper() or "OVERLOADED" in msg.upper():
        return RuntimeError(
            "Serviço do Gemini temporariamente sobrecarregado (erro 503) mesmo após novas tentativas. "
            "Tente novamente em alguns segundos."
        )
    if "404" in msg or "NOT_FOUND" in msg:
        return RuntimeError(
            "Modelo Gemini não encontrado ou indisponível para sua chave de API."
        )
    return RuntimeError(f"Erro na API do Gemini: {erro}")


def _chamar_gemini_com_retry(
    modelo: str,
    contents: list,
    config: types.GenerateContentConfig,
    max_tentativas: int = 4,
    espera_base: float = 2.0,
):
    """
    Executa generate_content com retry automático (backoff exponencial + jitter)
    para erros temporários como 503 UNAVAILABLE / sobrecarga.
    """
    client = get_gemini_client()
    ultimo_erro = None

    for tentativa in range(1, max_tentativas + 1):
        try:
            return client.models.generate_content(
                model=modelo,
                contents=contents,
                config=config,
            )
        except Exception as e:
            ultimo_erro = e
            if _eh_erro_transitorio(e):
                if tentativa < max_tentativas:
                    atraso = espera_base * (2 ** (tentativa - 1)) + random.uniform(0.2, 0.8)
                    logging.warning(
                        f"Erro transitório no Gemini (tentativa {tentativa}/{max_tentativas}): {e}. "
                        f"Tentando novamente em {atraso:.1f}s..."
                    )
                    time.sleep(atraso)
                    continue
                if modelo != MODELO_FALLBACK:
                    logging.warning(
                        f"{modelo} indisponível após {max_tentativas} tentativas; "
                        f"usando fallback {MODELO_FALLBACK}."
                    )
                    try:
                        return client.models.generate_content(
                            model=MODELO_FALLBACK,
                            contents=contents,
                            config=config,
                        )
                    except Exception as e_fb:
                        raise _tratar_erro_gemini(e_fb) from e_fb
            raise _tratar_erro_gemini(e) from e

    raise _tratar_erro_gemini(ultimo_erro)


# ==============================================================================
# Prompts (raw strings para evitar warnings com barras invertidas do LaTeX)
# ==============================================================================
INSTRUCOES = r"""
Você é um assistente de IA especialista em OCR matemático que converte anotações manuscritas em **LaTeX puro**.
Seu objetivo é reproduzir o texto com **fidelidade total**, prestando atenção especial a:

1. **Equações inline**: identifique expressões matemáticas e envolva-as em `$...$`
   - ex: `E = m c^2` -> `$E = m c^2$`

2. **Equações de exibição** (bloco): envolva em `$$...$$`
   - garanta uma linha em branco antes e depois
   - preserve quebras de linha internas
   - ex:
     $$
     \int_a^b f(x)\,dx
     $$

3. **Comandos LaTeX**: use sempre `\int`, `\sum`, `\frac{}{}`, subscritos `_{}`, sobrescritos `^{}` etc., sem simplificar ou omitir nada.

4. **Texto normal**: mantenha parágrafos, espaçamentos e quebras de linha exatamente como no manuscrito.

5. **Nada extra**: não adicione títulos, legendas, comentários ou blocos de código além da conversão solicitada.
"""

INSTRUCOES_MARKDOWN = r"""
Você é um assistente de IA que converte anotações manuscritas em Markdown com suporte a LaTeX.
Seu objetivo é reproduzir o texto exatamente, incluindo espaços e quebras de linha nas equações.

Regras essenciais:
1. Identifique expressões matemáticas inline e envolva-as em `$...$`, sem alterar espaçamentos internos.
2. Equações em bloco devem ficar entre `$$...$$` com linha em branco antes e depois.
3. Use comandos LaTeX padrão (ex: `\int`, `\sum`, `\frac`, `_{}`, `^{}`).
4. Preserve quebras de parágrafo e espaçamento entre blocos de texto.
5. Não adicione observações, títulos ou comentários extras — apenas o texto formatado.
"""

INSTRUCOES_LATEX = r"""
A partir do texto que vou fornecer, estruture um código LaTeX com uma formatação limpa,
organizada e visualmente agradável (seguindo boas práticas de formatação de documentos).
Não modifique o conteúdo do texto de forma alguma.
A saída deve ser todo esse texto em LaTeX completo, pronto para compilar.
Não coloque nenhum texto adicional, apenas o código LaTeX. Não use ```latex antes do texto nem ``` no final.
Use uma estrutura básica de documento LaTeX, incluindo `\documentclass{article}` e pacotes matemáticos necessários.
"""

ESTRUTURAR_MD = r"""
A partir do texto que vou fornecer, estruture um código Markdown com uma formatação limpa,
organizada e visualmente agradável.
Para notações matemáticas, utilize a sintaxe de LaTeX para equações inline (`$...$`) ou em bloco (`$$...$$`).
Não adicione, remova ou modifique qualquer conteúdo matemático.
A saída deve ser apenas o código Markdown completo, sem explicações ou blocos de código (```).
"""

PROMPT_ESTRUTURADO = r"""
Você é um escrivão digital especialista em transcrição de anotações manuscritas (papel, quadro ou tablet) com fórmulas matemáticas.
Analise cuidadosamente a imagem fornecida e transcreva todo o conteúdo com **fidelidade total**, sem inventar, resumir ou omitir nada.

Retorne um JSON estruturado com dois campos:
1. `markdown`: texto transcrito em Markdown limpo e legível, com equações inline em `$...$` e equações em bloco em `$$...$$` (com linha em branco antes e depois).
2. `latex`: documento LaTeX completo e pronto para compilação (`\documentclass{article}`, `\usepackage[utf8]{inputenc}`, `\usepackage[brazil]{babel}`, `\usepackage{amsmath, amssymb}`, `\begin{document}...\end{document}`) reproduzindo fielmente todo o conteúdo.

Não envolva o conteúdo dos campos em cercas de código (```).
"""


# ==============================================================================
# Funções de Geração com Gemini
# ==============================================================================
def gerar_estruturado(
    imagem_bytes: bytes,
    type: str = "image/png",
    modelo: str = MODELO_PADRAO,
) -> tuple[str, str]:
    """
    Faz uma única chamada estruturada à API do Gemini (com retry para 503) e retorna (markdown, latex).
    """
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_bytes(mime_type=type, data=imagem_bytes),
                types.Part.from_text(text=PROMPT_ESTRUTURADO),
            ],
        )
    ]

    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=ResultadoDigitalizacao,
        temperature=0.1,
    )

    resposta = _chamar_gemini_com_retry(modelo=modelo, contents=contents, config=config)

    # Tenta usar a resposta tipada do SDK primeiro
    parsed = getattr(resposta, "parsed", None)
    if parsed is not None:
        return parsed.markdown.strip(), parsed.latex.strip()

    # Fallback para parsing manual de JSON
    texto = (resposta.text or "").strip()
    try:
        dados = json.loads(texto)
        return dados.get("markdown", "").strip(), dados.get("latex", "").strip()
    except Exception:
        return texto, ""


def generate(imagem_bytes: bytes, type: str, modelo: str = MODELO_PADRAO) -> str:
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_bytes(mime_type=type, data=imagem_bytes),
                types.Part.from_text(text=INSTRUCOES),
            ],
        )
    ]
    config = types.GenerateContentConfig(response_mime_type="text/plain")
    resposta = _chamar_gemini_com_retry(modelo=modelo, contents=contents, config=config)
    return (resposta.text or "").strip()


def gerar_markdown(imagem_bytes: bytes, type: str, modelo: str = MODELO_PADRAO) -> str:
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_bytes(mime_type=type, data=imagem_bytes),
                types.Part.from_text(text=INSTRUCOES_MARKDOWN),
            ],
        )
    ]
    config = types.GenerateContentConfig(response_mime_type="text/plain")
    resposta = _chamar_gemini_com_retry(modelo=modelo, contents=contents, config=config)
    return (resposta.text or "").strip()


def estruturar_latex(texto: str, modelo: str = MODELO_PADRAO) -> str:
    combined_prompt = f"{INSTRUCOES_LATEX}\n\nTexto de entrada:\n{texto}"
    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=combined_prompt)],
        )
    ]
    config = types.GenerateContentConfig(response_mime_type="text/plain")
    resposta = _chamar_gemini_com_retry(modelo=modelo, contents=contents, config=config)
    return (resposta.text or "").strip()


def estruturar_markdown(texto: str, modelo: str = MODELO_PADRAO) -> str:
    combined_prompt = f"{ESTRUTURAR_MD}\n\nTexto de entrada:\n{texto}"
    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=combined_prompt)],
        )
    ]
    config = types.GenerateContentConfig(response_mime_type="text/plain")
    resposta = _chamar_gemini_com_retry(modelo=modelo, contents=contents, config=config)
    return (resposta.text or "").strip()


# ==============================================================================
# Firebase Firestore
# ==============================================================================
@st.cache_resource
def conectar_firebase():
    try:
        firebase_admin.get_app()
    except ValueError:
        cred = credentials.Certificate(dict(st.secrets["firebase"]))
        firebase_admin.initialize_app(cred)
    return firestore.client()


def salvar_saidas(
    markdown: str,
    latex: str,
    markdown_estruturado: str,
    latex_estruturado: str,
    imagem_bytes: bytes | None = None,
    modelo: str | None = None,
    nome_arquivo: str | None = None,
):
    """
    Salva as saídas de processamento (Markdown e LaTeX) no Firestore.
    Usa timestamp com microssegundos para evitar colisão em uploads em lote.
    """
    if not hasattr(st.user, "email") or not st.user.email:
        logging.warning("Tentativa de salvar saída sem usuário autenticado.")
        return False

    try:
        db = conectar_firebase()
        colecao = "usuarios2"
        doc_id = datetime.now().strftime("%Y%m%d%H%M%S%f")

        referencia = (
            db.collection(colecao)
            .document(st.user.email)
            .collection("saidas")
            .document(doc_id)
        )

        dicionario = {
            "saida_markdown": markdown,
            "saida_latex": latex,
            "markdown_estruturado": markdown_estruturado,
            "latex_estruturado": latex_estruturado,
            "criado_em": datetime.now().isoformat(),
        }

        if modelo:
            dicionario["modelo"] = modelo
        if nome_arquivo:
            dicionario["nome_arquivo"] = nome_arquivo
        if imagem_bytes:
            dicionario["imagem"] = base64.b64encode(imagem_bytes).decode("utf-8")

        referencia.set(dicionario)
        logging.info(f"Saída salva com sucesso. DocID={referencia.id}, User={st.user.email}")
        return referencia.id

    except Exception as e:
        logging.error(f"Erro ao salvar saída no Firestore: {e}", exc_info=True)
        return False


def login_usuario() -> bool:
    """
    Registra ou atualiza dados do usuário no Firestore.
    Retorna True se for o primeiro login, False caso contrário.
    """
    if not hasattr(st.user, "email") or not st.user.email:
        return False

    db = conectar_firebase()
    doc_ref = db.collection("usuarios2").document(st.user.email)
    doc = doc_ref.get()

    agora = datetime.now().isoformat()
    if not doc.exists:
        doc_ref.set(
            {
                "email": st.user.email,
                "nome": getattr(st.user, "name", ""),
                "primeiro_acesso": agora,
                "ultimo_acesso": agora,
            }
        )
        return True

    doc_ref.set({"ultimo_acesso": agora}, merge=True)
    return False


# ==============================================================================
# Envio de E-mail
# ==============================================================================
def enviar_emails(documento: str, lista_destinatarios: list[str]):
    email_remetente = st.secrets["gmail"]["email"]
    senha_app = st.secrets["gmail"]["app_password"]
    nome_remetente = st.secrets["gmail"]["nome"]

    assunto = "Seu código do Mestre Digitalizador está pronto!"
    corpo_texto = "Segue em anexo o seu código em LaTeX e Markdown."

    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = formataddr((nome_remetente, email_remetente))
    msg["To"] = ", ".join(lista_destinatarios)
    msg.set_content(corpo_texto)
    msg.add_alternative(documento, subtype="plain")

    try:
        contexto_ssl = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=contexto_ssl) as servidor:
            servidor.login(email_remetente, senha_app)
            servidor.send_message(msg)
        return True, f"E-mail enviado com sucesso para {len(lista_destinatarios)} destinatário(s)!"
    except Exception as e:
        return False, f"Ocorreu um erro inesperado: {e}"
