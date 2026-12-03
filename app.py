import os
import re
import streamlit as st
from pypdf import PdfReader
from groq import Groq

# 1. Configuração da página
st.set_page_config(page_title="Assistente Virtual EAJ/UFRN", page_icon="🎓")
st.title("🎓 Assistente Virtual — EAJ / UFRN")
st.caption("Tire suas dúvidas sobre editais, calendário acadêmico e normas da escola.")

# 2. Barra lateral para inserir a chave da Groq com segurança (ou puxar dos Secrets)
with st.sidebar:
    st.header("Configuração")
    api_key_input = st.text_input("Cole sua GROQ_API_KEY:", type="password")
    st.markdown("---")
    st.info("**Aviso Ético:** Não envie dados pessoais sensíveis como CPF, matrícula ou senhas nesta conversa.")

# Pega a chave digitada na barra lateral ou configurada no servidor (Streamlit Secrets)
api_key = api_key_input or st.secrets.get("GROQ_API_KEY", "")

# 3. Carregamento e cache da base de conhecimento (lê os PDFs apenas 1 vez)
@st.cache_data
def carregar_base_conhecimento(pasta="Dados_prog_IA"):
    texto_completo = ""
    if not os.path.exists(pasta):
        return ""
    for arquivo in os.listdir(pasta):
        caminho = os.path.join(pasta, arquivo)
        if arquivo.endswith(".pdf"):
            leitor = PdfReader(caminho)
            texto_completo += f"\n--- DOCUMENTO: {arquivo} ---\n"
            for pagina in leitor.pages:
                texto = pagina.extract_text()
                if texto:
                    texto_completo += texto + "\n"
    return " ".join(texto_completo.split())

base_eaj = carregar_base_conhecimento()

# 4. Função de busca de contexto ranqueada (RAG aprimorado)
def obter_contexto_relevante(pergunta, base_texto, limite_caracteres=8000):
    palavras = [p.lower() for p in re.findall(r'\w+', pergunta) if len(p) > 3]
    # Divide o texto em blocos de ~400 caracteres para manter o contexto das tabelas/datas
    blocos = [base_texto[i:i+400] for i in range(0, len(base_texto), 300)]
    
    # Pontua cada bloco pela quantidade de palavras-chave da pergunta encontradas nele
    blocos_pontuados = []
    for bloco in blocos:
        pontos = sum(1 for p in palavras if p in bloco.lower())
        if pontos > 0:
            blocos_pontuados.append((pontos, bloco))
            
    # Ordena dos mais relevantes para os menos relevantes
    blocos_pontuados.sort(key=lambda x: x[0], reverse=True)
    contexto = "\n...\n".join([b[1] for b in blocos_pontuados])
    return contexto[:limite_caracteres] if contexto else base_texto[:limite_caracteres]

# 5. Seleciona automaticamente o modelo ativo na conta Groq
@st.cache_resource
def selecionar_modelo(chave):
    client = Groq(api_key=chave)
    disponiveis = [m.id for m in client.models.list().data]
    preferenciais = ["qwen/qwen3.8-27b", "allam-2-7b", "llama-3.3-70b-versatile", "llama3-8b-8192"]
    for m in preferenciais:
        if m in disponiveis:
            return m
    filtrados = [m for m in disponiveis if not any(x in m for x in ["whisper", "guard", "vision", "orpheus"])]
    return filtrados[0] if filtrados else disponiveis[0]

# 6. Histórico da conversa na interface
if "mensagens" not in st.session_state:
    st.session_state.mensagens = [
        {"role": "assistant", "content": "Olá! Sou o assistente virtual da EAJ/UFRN. Como posso ajudar você hoje?"}
    ]

for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 7. Campo de entrada do usuário e resposta do Modelo Fundacional
if pergunta := st.chat_input("Digite sua dúvida sobre editais ou calendário..."):
    if not api_key:
        st.warning("Por favor, insira sua GROQ_API_KEY na barra lateral esquerda para começar.")
        st.stop()
    if not base_eaj:
        st.error("Pasta 'dados' vazia ou não encontrada. Verifique os PDFs no repositório.")
        st.stop()

    # Exibe a pergunta do aluno
    st.session_state.mensagens.append({"role": "user", "content": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)

    # Gera a resposta usando o modelo fundacional
    with st.chat_message("assistant"):
        with st.spinner("Consultando documentos oficiais..."):
            client = Groq(api_key=api_key.strip())
            modelo_ativo = selecionar_modelo(api_key.strip())
            contexto = obter_contexto_relevante(pergunta, base_eaj)

            system_prompt = f"""
            Você é o Assistente Virtual Oficial da Escola Agrícola de Jundiaí (EAJ/UFRN).
            REGRAS ESTRITAS:
            1. Responda EXCLUSIVAMENTE com base nos documentos fornecidos abaixo.
            2. Se a resposta não estiver nos documentos, diga educadamente: "Não encontrei essa informação nos documentos oficiais disponíveis. Recomendo entrar em contato diretamente com a secretaria da EAJ."
            3. Nunca invente datas, regras ou prazos.
            4. Não solicite nem armazene dados pessoais sensíveis.

            DOCUMENTOS OFICIAIS DA EAJ:
            {contexto}
            """

            resposta = client.chat.completions.create(
                model=modelo_ativo,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": pergunta}
                ],
                temperature=0.1,
                max_tokens=512
            )
            texto_resposta = resposta.choices[0].message.content
            st.markdown(texto_resposta)
            st.session_state.mensagens.append({"role": "assistant", "content": texto_resposta})
