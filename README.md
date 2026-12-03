Assistente Virtual Inteligente — EAJ / UFRN

Chatbot desenvolvido como projeto final da disciplina de **Inteligência Artificial**, utilizando **Modelos Fundacionais** (via API Groq) e arquitetura **RAG (Retrieval-Augmented Generation)** para responder dúvidas acadêmicas com base nos editais e no calendário oficial da Escola Agrícola de Jundiaí (EAJ/UFRN).

Links do Projeto
- Aplicativo Web (Streamlit): [https://chatbot-eaj-eweuzb6anocgqknpacqfzj.streamlit.app](https://chatbot-eaj-eweuzb6anocgqknpacqfzj.streamlit.app/)
- Notebook de Prototipagem (Google Colab): https://colab.research.google.com/drive/1uY3kXD02lYSg_AzwE6FOSyqm7v-qhr5e

Tecnologias Utilizadas
- Python 3
- Streamlit (Interface Web)
- Groq API (Inferência com Modelos Fundacionais)
- PyPDF (Extração de texto dos documentos oficiais)

Base de Conhecimento (`Dados_prog_IA/`)
- `EDITAL-EAJ-2026.pdf`
- `Edital_04-2025_RE_Moradia_20...pdf`
- `calendario_universitario.pdf`

Diretrizes Éticas e Anti-Alucinação
- O assistente responde exclusivamente com base nos documentos fornecidos.
- Caso a informação não conste na base oficial, o sistema recusa responder e orienta o aluno a procurar a secretaria.
- Nenhum dado pessoal sensível (CPF, senha ou matrícula) é coletado ou armazenado.
