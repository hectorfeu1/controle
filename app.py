import streamlit as st
from datetime import date, datetime
import os

# ==================================================
# CONFIGURAÇÃO
# ==================================================
st.set_page_config(page_title="Dashboard Executivo de Projetos", layout="wide")
st.title("📊 Dashboard Executivo de Projetos")

# ==================================================
# ESTRUTURA PADRÃO (ANTI-ERRO)
# ==================================================
def estrutura_padrao(projeto):
    projeto.setdefault("nome", "Projeto Sem Nome")
    projeto.setdefault("inicio", date.today())
    projeto.setdefault("fim", date.today())
    projeto.setdefault("status", "Planejamento")
    projeto.setdefault("comentarios", [])
    return projeto

# ==================================================
# SALVAR TXT
# ==================================================
def salvar_txt(nome_projeto, texto):
    pasta = "Projetos"
    os.makedirs(pasta, exist_ok=True)

    nome_arquivo = f"{pasta}/{nome_projeto.replace(' ', '_')}.txt"

    with open(nome_arquivo, "a", encoding="utf-8") as f:
        f.write(texto + "\n")

# ==================================================
# PROGRESSO POR TEMPO
# ==================================================
def calcular_progresso(inicio, fim):
    hoje = date.today()

    if hoje < inicio:
        return 0

    duracao_total = (fim - inicio).days
    if duracao_total <= 0:
        return 1

    dias_passados = (hoje - inicio).days
    progresso = dias_passados / duracao_total

    return max(0, min(progresso, 1))

# ==================================================
# INICIALIZAÇÃO
# ==================================================
if "projetos" not in st.session_state:
    st.session_state.projetos = []

for i in range(len(st.session_state.projetos)):
    st.session_state.projetos[i] = estrutura_padrao(st.session_state.projetos[i])

# ==================================================
# DASHBOARD EXECUTIVO TOPO
# ==================================================
st.subheader("📈 Indicadores Gerais")

total = len(st.session_state.projetos)
execucao = sum(1 for p in st.session_state.projetos if p["status"] == "Execução")
finalizados = sum(1 for p in st.session_state.projetos if p["status"] == "Finalizado")

progresso_medio = 0
if total > 0:
    progresso_medio = sum(
        calcular_progresso(p["inicio"], p["fim"])
        for p in st.session_state.projetos
    ) / total * 100

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de Projetos", total)
col2.metric("Em Execução", execucao)
col3.metric("Finalizados", finalizados)
col4.metric("Progresso Médio (%)", f"{progresso_medio:.1f}%")

st.divider()

# ==================================================
# CRIAR NOVO PROJETO
# ==================================================
st.subheader("➕ Criar Novo Projeto")

col1, col2, col3 = st.columns(3)

with col1:
    nome = st.text_input("Nome do Projeto")

with col2:
    data_inicio = st.date_input("Data de Início", value=date.today())

with col3:
    data_fim = st.date_input("Data de Fim", value=date.today())

if st.button("Criar Projeto"):
    if nome and data_fim >= data_inicio:

        novo_projeto = estrutura_padrao({
            "nome": nome,
            "inicio": data_inicio,
            "fim": data_fim
        })

        st.session_state.projetos.append(novo_projeto)

        registro = f"""
==============================
PROJETO CRIADO
Data: {datetime.now().strftime("%d/%m/%Y %H:%M")}
Nome: {nome}
Início: {data_inicio}
Fim: {data_fim}
==============================
"""
        salvar_txt(nome, registro)

        st.success("Projeto criado com sucesso!")
    else:
        st.error("Verifique as informações.")

st.divider()

# ==================================================
# CARDS DOS PROJETOS
# ==================================================
st.subheader("📁 Projetos")

status_opcoes = ["Planejamento", "Execução", "Testes", "Finalizado"]

for i, projeto in enumerate(st.session_state.projetos):

    projeto = estrutura_padrao(projeto)
    progresso = calcular_progresso(projeto["inicio"], projeto["fim"])

    # Definir cor lateral
    if progresso < 0.5:
        cor = "#16a34a"  # verde
    elif progresso < 0.8:
        cor = "#facc15"  # amarelo
    else:
        cor = "#dc2626"  # vermelho

    st.markdown(
        f"""
        <div style="
            padding:20px;
            border-radius:12px;
            margin-bottom:15px;
            background-color:#1f2937;
            border-left:8px solid {cor};
        ">
            <h4>{projeto['nome']}</h4>
            <p><b>Status:</b> {projeto['status']}</p>
            <p><b>Início:</b> {projeto['inicio']} | <b>Fim:</b> {projeto['fim']}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.expander("🔍 Abrir Projeto"):

        st.progress(progresso)
        st.write(f"Progresso: {round(progresso*100,1)}%")

        # Atualizar status
        novo_status = st.selectbox(
            "Atualizar Status",
            status_opcoes,
            index=status_opcoes.index(projeto["status"]),
            key=f"status_{i}"
        )

        if novo_status != projeto["status"]:
            projeto["status"] = novo_status

            registro = f"""
--- STATUS ALTERADO ---
Data: {datetime.now().strftime("%d/%m/%Y %H:%M")}
Novo Status: {novo_status}
------------------------
"""
            salvar_txt(projeto["nome"], registro)

        # Comentários
        st.markdown("### 📝 Nova Observação")

        novo_comentario = st.text_area(
            "Descreva o andamento:",
            key=f"coment_{i}"
        )

        if st.button("Salvar Observação", key=f"save_{i}"):

            if novo_comentario.strip() != "":
                data_registro = datetime.now().strftime("%d/%m/%Y %H:%M")

                projeto["comentarios"].append({
                    "data": data_registro,
                    "texto": novo_comentario
                })

                registro = f"""
--- NOVA OBSERVAÇÃO ---
Data: {data_registro}
Observação: {novo_comentario}
------------------------
"""
                salvar_txt(projeto["nome"], registro)

                st.success("Observação registrada!")

        # Histórico
        if projeto["comentarios"]:
            st.markdown("### 📜 Histórico")
            for comentario in reversed(projeto["comentarios"]):
                st.markdown(f"**{comentario['data']}**")
                st.write(comentario["texto"])
                st.markdown("---")

    st.divider()
