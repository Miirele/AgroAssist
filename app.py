import streamlit as st
import google.generativeai as genai
from PIL import Image
from datetime import datetime

# ==========================================
# CONFIGURAÇÃO DA API
# ==========================================
API_KEY = "SUA_API_KEY"

genai.configure(api_key=API_KEY)

modelo = genai.GenerativeModel("gemini-1.5-flash")

# ==========================================
# CONFIGURAÇÃO DA PÁGINA
# ==========================================
st.set_page_config(
    page_title="AgroAssist",
    page_icon="🌱"
)

st.title("🌱 AgroAssist")
st.write("Seu assistente virtual especialista em Agricultura.")

# ==========================================
# MEMÓRIA DA CONVERSA
# ==========================================
if "historico" not in st.session_state:
    st.session_state.historico = []

# Botão limpar histórico
if st.button("Limpar conversa"):
    st.session_state.historico = []
    st.rerun()

# ==========================================
# CONTEXTO DO HORÁRIO
# ==========================================
hora = datetime.now().hour

if hora < 12:
    contexto_horario = """
    É período da manhã.
    Dê orientações agrícolas voltadas para atividades da manhã.
    """

elif hora < 18:
    contexto_horario = """
    É período da tarde.
    Dê orientações agrícolas voltadas para atividades da tarde.
    """

else:
    contexto_horario = """
    É período da noite.
    Dê orientações para planejamento do próximo dia.
    """

# ==========================================
# EXIBE HISTÓRICO
# ==========================================
for msg in st.session_state.historico:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ==========================================
# CHAT
# ==========================================
pergunta = st.chat_input("Digite sua pergunta")

if pergunta:

    st.session_state.historico.append(
        {
            "role": "user",
            "content": pergunta
        }
    )

    with st.chat_message("user"):
        st.markdown(pergunta)

    historico_texto = ""

    for msg in st.session_state.historico:
        historico_texto += f"{msg['role']}: {msg['content']}\n"

    prompt = f"""
    Você é AgroAssist.

    Seu nome é AgroAssist e você é especialista APENAS em Agricultura.

    Nunca responda perguntas sobre:
    - futebol
    - política
    - programação
    - filmes
    - qualquer assunto que não seja agricultura.

    Caso o usuário faça uma pergunta fora da área agrícola,
    responda educadamente que você só pode ajudar com agricultura.

    {contexto_horario}

    Histórico da conversa:
    {historico_texto}

    Pergunta atual:
    {pergunta}

    Responda em português de forma amigável e humana.
    """

    resposta = modelo.generate_content(prompt)

    texto_resposta = resposta.text

    with st.chat_message("assistant"):
        st.markdown(texto_resposta)

    st.session_state.historico.append(
        {
            "role": "assistant",
            "content": texto_resposta
        }
    )

# ==========================================
# ANÁLISE DE IMAGEM
# ==========================================
st.divider()

st.subheader("📷 Análise de Plantas")

imagem = st.file_uploader(
    "Envie uma foto da planta",
    type=["jpg", "jpeg", "png"]
)

if imagem:

    img = Image.open(imagem)

    st.image(img, caption="Imagem enviada", use_container_width=True)

    if st.button("Analisar imagem"):

        resposta_imagem = modelo.generate_content(
            [
                """
                Analise a imagem enviada.

                Identifique:

                - possíveis doenças;
                - possíveis pragas;
                - estado visível da planta;
                - condições aparentes do solo;
                - recomendações agrícolas.

                Responda em português.
                """,
                img
            ]
        )

        st.success("Análise concluída!")

        st.write(resposta_imagem.text)