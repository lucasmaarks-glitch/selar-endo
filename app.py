import streamlit as st
from datetime import date
import sqlite3
import pandas as pd
import os
import base64

st.set_page_config(page_title="Selar Endo", page_icon="🦷", layout="wide")

# ==========================================
# 1. CSS GERAL E ESTILIZAÇÃO VISUAL
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Lusitana:wght@400;700&display=swap');

/* Estilos Gerais */
h1, h2, h3, h4, h5, h6, p, label, button, input, textarea, li, a, th, td { font-family: 'Lusitana', serif !important; }
.stApp { background-color: #FFF5F7 !important; }
[data-testid="stSidebar"] { background-color: #FCE8EC !important; border-right: 1px solid #E6D0D4; }
h1, h2, h3 { color: #8C5C67 !important; font-weight: normal !important; }
p, label { color: #8C5C67 !important; }

/* Centralização Vertical Total da Barra Lateral */
[data-testid="stSidebar"] > div:first-child {
    display: flex; flex-direction: column; justify-content: center; height: 100vh; padding-top: 0 !important;
}

/* Botões */
button[kind="secondary"], button[kind="primary"], form button {
    background-color: transparent !important; border: 1.5px solid #8C5C67 !important;
    color: #8C5C67 !important; border-radius: 12px !important; padding: 10px 24px !important; z-index: 10;
}
button[kind="secondary"]:hover, button[kind="primary"]:hover, form button:hover {
    background-color: #8C5C67 !important; color: #FFF5F7 !important;
}

div[data-testid="stPopover"] span { display: none !important; }

/* Inputs e Selects */
div[data-baseweb="input"], div[data-baseweb="textarea"], div[data-baseweb="select"] {
    background-color: transparent !important; border: 1.5px solid #8C5C67 !important; border-radius: 12px !important; z-index: 10;
}
div[data-baseweb="input"] > div, div[data-baseweb="textarea"] > div, div[data-baseweb="select"] > div {
    background-color: transparent !important; border: none !important;
}

/* Uploader de arquivo */
div[data-testid="stFileUploader"] { background-color: transparent !important; border: 1.5px solid #8C5C67 !important; border-radius: 12px !important; padding: 10px; }

/* Radio buttons */
div[role="radiogroup"] label { color: #8C5C67 !important; }
div[data-testid="stForm"] { position: relative; z-index: 10; }

/* Configuração da Marca D'água Oculta */
.watermark-overlay {
    position: fixed; bottom: -30px; right: -30px; width: 35vw; max-width: 500px; min-width: 300px; opacity: 0.50 !important; z-index: 0; pointer-events: none;
}
.watermark-overlay img { width: 100%; height: auto; }

/* Cabeçalho da Tabela Financeira Mockup */
.header-financeiro {
    background-color: #9c6f78; padding: 10px; border-radius: 8px 8px 0 0; color: #FFF5F7 !important; font-weight: bold;
}

.quote-footer {
    text-align: center; font-style: italic; color: #8C5C67; opacity: 0.7; margin-top: 40px; font-size: 1.2rem;
}
</style>
""", unsafe_allow_html=True)

if os.path.exists("watermark.png"):
    with open("watermark.png", "rb") as img_file:
        w_img_b64 = base64.b64encode(img_file.read()).decode()
    st.markdown(f'<div class="watermark-overlay"><img src="data:image/png;base64,{w_img_b64}"></div>', unsafe_allow_html=True)

# ==========================================
# 2. BANCO DE DADOS E FUNÇÕES
# ==========================================
def conectar_banco(): return sqlite3.connect("clinica_selar_v2.db")

def criar_tabelas():
    conn = conectar_banco()
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS pacientes (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL, cpf TEXT UNIQUE NOT NULL, telefone TEXT, nascimento TEXT, convenio TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS agenda (id INTEGER PRIMARY KEY AUTOINCREMENT, paciente_id INTEGER NOT NULL, data_consulta TEXT NOT NULL, horario_consulta TEXT NOT NULL, procedimento TEXT, convenio TEXT, status TEXT NOT NULL DEFAULT 'Aguardando', raio_x TEXT DEFAULT 'Não', FOREIGN KEY (paciente_id) REFERENCES pacientes(id))")
    cursor.execute("CREATE TABLE IF NOT EXISTS prontuarios (id INTEGER PRIMARY KEY AUTOINCREMENT, paciente_id INTEGER NOT NULL, data_registro TEXT NOT NULL, descricao TEXT NOT NULL, FOREIGN KEY (paciente_id) REFERENCES pacientes(id))")
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS financeiro (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            data_registro TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)
    
    def add_col(table, col, tipo, default):
        cursor.execute(f"PRAGMA table_info({table})")
        if col not in [i[1] for i in cursor.fetchall()]: 
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {col} {tipo} DEFAULT '{default}'")
            
    add_col("agenda", "raio_x", "TEXT", "Não")
    add_col("prontuarios", "dente", "TEXT", "")
    add_col("prontuarios", "odontometria", "TEXT", "")
    add_col("prontuarios", "instrumentacao", "TEXT", "")
    add_col("prontuarios", "curativo", "TEXT", "")
    add_col("prontuarios", "radiografia", "TEXT", "")
    add_col("financeiro", "porcentagem_convenio", "REAL", "0.0")
    
    conn.commit()
    conn.close()

def listar_pacientes():
    conn = conectar_banco()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome FROM pacientes ORDER BY nome")
    dados = cursor.fetchall()
    conn.close()
    return dados

criar_tabelas()

def renderizar_titulo(texto):
    caminho_icone = "icone_titulo.png" 
    if os.path.exists(caminho_icone):
        with open(caminho_icone, "rb") as img_file:
            img_b64 = base64.b64encode(img_file.read()).decode()
        st.markdown(f"<h1 style='text-align: center; margin-top: 20px;'><img src='data:image/png;base64,{img_b64}' style='width: 45px; vertical-align: middle; margin-right: 12px; margin-bottom: 8px;'>{texto}</h1>", unsafe_allow_html=True)
    else:
        st.markdown(f"<h1 style='text-align: center; margin-top: 20px;'>🦷 {texto}</h1>", unsafe_allow_html=True)

if 'pagina_atual' not in st.session_state: st.session_state.pagina_atual = "Início"
def mudar_pagina(nova_pagina): st.session_state.pagina_atual = nova_pagina

# ==========================================
# 3. BARRA LATERAL
# ==========================================
caminho_logo_lateral = "logo_lateral.png" 

if os.path.exists(caminho_logo_lateral):
    with open(caminho_logo_lateral, "rb") as img_file:
        logo_b64 = base64.b64encode(img_file.read()).decode()
    st.sidebar.markdown(f"""
        <div style="display: flex; justify-content: center; width: 100%; margin-bottom: 20px;">
            <img src="data:image/png;base64,{logo_b64}" style="width: 200px; max-width: 85%; height: auto;">
        </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.markdown('<div style="display: flex; justify-content: center; margin-bottom: 20px;"><h1>🦷</h1></div>', unsafe_allow_html=True)

if st.session_state.pagina_atual != "Início":
    st.sidebar.button("🏠 Voltar ao Início", on_click=mudar_pagina, args=("Início",), use_container_width=True)

# ==========================================
# 4. ROTAS / TELAS
# ==========================================
if st.session_state.pagina_atual == "Início":
    renderizar_titulo("Bem vinda!")
    st.write("---")
    
    col1, col2, col3, col4, col5, col6 = st.columns([0.5, 2, 2, 2, 2, 0.5])
    with col2: st.button("Agenda", use_container_width=True, on_click=mudar_pagina, args=("Agenda",))
    with col3: st.button("Pacientes", use_container_width=True, on_click=mudar_pagina, args=("Pacientes",))
    with col4: st.button("Prontuários", use_container_width=True, on_click=mudar_pagina, args=("Prontuários",))
    with col5: st.button("Financeiro", use_container_width=True, on_click=mudar_pagina, args=("Financeiro",))

elif st.session_state.pagina_atual == "Agenda":
    renderizar_titulo("Agenda de consultas")
    tab_visualizar, tab_agendar = st.tabs(["Consultas agendadas", "+ Marcar nova consulta"])
    
    with tab_visualizar:
        data_busca = st.date_input("Escolha o dia", date.today(), format="DD/MM/YYYY")
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute("SELECT agenda.id, agenda.horario_consulta, pacientes.nome, agenda.procedimento, agenda.convenio, agenda.status, agenda.raio_x, agenda.data_consulta FROM agenda JOIN pacientes ON agenda.paciente_id = pacientes.id WHERE agenda.data_consulta = ? ORDER BY agenda.horario_consulta", (data_busca.strftime("%d/%m/%Y"),))
        consultas = cursor.fetchall()
        conn.close()
        
        if consultas:
            c_cab = st.columns([1, 3, 2, 2, 2, 2, 1.5])
            c_cab[0].write("**Hora**"); c_cab[1].write("**Paciente**"); c_cab[2].write("**Proc.**"); c_cab[3].write("**Conv.**"); c_cab[4].write("**Status**"); c_cab[5].write("**Raio-X**"); c_cab[6].write("**Ações**")
            
            for c in consultas:
                c_id, hora, nome, proc, conv, status, rx, data_cons_atual = c
                cols = st.columns([1, 3, 2, 2, 2, 2, 1.5])
                cols[0].write(hora); cols[1].write(nome); cols[2].write(proc); cols[3].write(conv); cols[4].write(status)
                
                novo_rx = cols[5].selectbox(f"rx_{c_id}", ["Não", "Sim"], index=1 if rx == "Sim" else 0, label_visibility="collapsed", key=f"key_{c_id}")
                if novo_rx != rx:
                    conn = conectar_banco(); cursor = conn.cursor()
                    cursor.execute("UPDATE agenda SET raio_x = ? WHERE id = ?", (novo_rx, c_id))
                    conn.commit(); conn.close(); st.rerun()
                
                with cols[6]:
                    with st.popover("📝 Reagendar", use_container_width=True):
                        with st.form(f"form_data_{c_id}"):
                            try:
                                d, m, y = map(int, data_cons_atual.split('/'))
                                data_atual_dt = date(y, m, d)
                            except:
                                data_atual_dt = date.today()
                                
                            nova_data = st.date_input("Escolha a nova data:", value=data_atual_dt, format="DD/MM/YYYY", key=f"new_date_{c_id}")
                            if st.form_submit_button("Confirmar"):
                                conn = conectar_banco(); cursor = conn.cursor()
                                cursor.execute("UPDATE agenda SET data_consulta = ? WHERE id = ?", (nova_data.strftime("%d/%m/%Y"), c_id))
                                conn.commit(); conn.close(); st.rerun()

    with tab_agendar:
        st.subheader("Agendar paciente")
        lista_pacientes = listar_pacientes()
        if not lista_pacientes:
            st.warning("Cadastre um paciente primeiro na aba 'Pacientes'.")
        else:
            opcoes_pacientes = {p[1]: p[0] for p in lista_pacientes}
            paciente_selecionado = st.selectbox("Selecionar paciente", list(opcoes_pacientes.keys()))
            
            with st.form("form_agenda"):
                col1, col2 = st.columns(2)
                with col1:
                    data_consulta = st.date_input("Data da consulta:", min_value=date.today(), format="DD/MM/YYYY")
                    procedimento = st.selectbox("Procedimento:", ["Avaliação", "Restauração", "Canal", "Limpeza"])
                with col2:
                    horario_consulta = st.selectbox("Horário:", ["08:00", "08:30", "09:00", "09:30", "10:00", "14:00", "14:30", "15:00", "16:00"])
                    convenio_agenda = st.text_input("Convênio:")
                
                c1, c2, c3 = st.columns([1, 2, 1])
                with c2:
                    botao_agendar = st.form_submit_button("Confirmar agendamento", use_container_width=True)
                
                if botao_agendar:
                    conn = conectar_banco()
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO agenda (paciente_id, data_consulta, horario_consulta, procedimento, convenio, status) VALUES (?, ?, ?, ?, ?, ?)", (opcoes_pacientes[paciente_selecionado], data_consulta.strftime("%d/%m/%Y"), horario_consulta, procedimento, convenio_agenda, "Aguardando"))
                    conn.commit()
                    conn.close()
                    st.success("✅ Agendado com sucesso!")

elif st.session_state.pagina_atual == "Financeiro":
    renderizar_titulo("Controle financeiro/Estoque")
    tab_resumo, tab_estoque, tab_novo = st.tabs(["Resumo e histórico", "Estoque", "+ Novo Lançamento"])
    
    with tab_resumo:
        meses = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
        hoje = date.today()
        st.write(f"**{meses[hoje.month - 1]}.{str(hoje.year)[2:]}**") 
        
        st.markdown("""
            <div class="header-financeiro">
                <div style="display: flex;">
                    <div style="flex: 2;">Data</div>
                    <div style="flex: 3;">Receita</div>
                    <div style="flex: 2;">% Convênio</div>
                    <div style="flex: 3;">Despesas</div>
                    <div style="flex: 2;">Total do Dia</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute("SELECT id, tipo, descricao, valor, data_registro, status, porcentagem_convenio FROM financeiro ORDER BY id ASC")
        movimentacoes = cursor.fetchall()
        conn.close()
        
        if movimentacoes:
            # 1. Primeiro passo: Calcular os TOTAIS DIÁRIOS
            totais_por_dia = {}
            for m in movimentacoes:
                m_id, tipo, desc, valor, data_reg, status, pct_conv = m
                if status == "Pago":
                    valor_liquido = valor
                    if tipo == "Receita" and pct_conv > 0:
                        valor_liquido = valor - (valor * (pct_conv / 100))
                    
                    if data_reg not in totais_por_dia:
                        totais_por_dia[data_reg] = 0
                        
                    if tipo == "Receita":
                        totais_por_dia[data_reg] += valor_liquido
                    else:
                        totais_por_dia[data_reg] -= valor
            
            # 2. Segundo passo: Montar e exibir as linhas com a soma isolada do dia
            linhas_exibicao = []
            for m in movimentacoes:
                m_id, tipo, desc, valor, data_reg, status, pct_conv = m
                
                # Desconta o convênio caso seja Receita e tenha % cadastrada
                valor_liquido = valor
                if tipo == "Receita" and pct_conv > 0:
                    valor_liquido = valor - (valor * (pct_conv / 100))
                
                receita_str = f"R$ {valor_liquido:,.2f}" if tipo == "Receita" else "-"
                despesa_str = f"R$ {valor:,.2f}" if tipo == "Despesa" else "-"
                conv_str = f"{pct_conv}%" if pct_conv > 0 else "-"
                
                linhas_exibicao.append({
                    "data": data_reg,
                    "rec_str": f"🟢 {receita_str}" if tipo == "Receita" else receita_str,
                    "conv_str": conv_str,
                    "desp_str": f"🔴 {despesa_str}" if tipo == "Despesa" else despesa_str,
                    "total_do_dia": totais_por_dia.get(data_reg, 0)
                })
            
            # Mostrando na tela na ordem invertida (mais recente no topo)
            for linha in reversed(linhas_exibicao):
                cols = st.columns([2, 3, 2, 3, 2])
                cols[0].write(linha["data"])
                cols[1].write(linha["rec_str"])
                cols[2].write(linha["conv_str"])
                cols[3].write(linha["desp_str"])
                cols[4].write(f"**R$ {linha['total_do_dia']:,.2f}**")
                st.divider()
        else:
            st.info("Nenhuma movimentação no período.")
            
        st.markdown('<div class="quote-footer">Seu sorriso merece cuidado,<br>seu dente merece ser salvo!</div>', unsafe_allow_html=True)

    with tab_estoque:
        st.write("Módulo de estoque em construção...")
        st.markdown('<div class="quote-footer">Seu sorriso merece cuidado,<br>seu dente merece ser salvo!</div>', unsafe_allow_html=True)

    with tab_novo:
        st.subheader("Registrar Entrada ou Saída")
        with st.form("form_financeiro"):
            col1, col2 = st.columns(2)
            with col1:
                tipo = st.selectbox("Tipo de Movimentação:", ["Receita", "Despesa"])
                descricao = st.text_input("Descrição:")
                pct_convenio = st.number_input("% Convênio (Opcional):", min_value=0.0, max_value=100.0, step=1.0)
            with col2:
                valor = st.number_input("Valor Bruto (R$):", min_value=0.0, format="%.2f", step=10.0)
                data_registro = st.date_input("Data:", date.today(), format="DD/MM/YYYY")
            
            status = st.radio("Status do Pagamento:", ["Pago", "Pendente"], horizontal=True)
            
            c1, c2, c3 = st.columns([1, 2, 1])
            with c2:
                if st.form_submit_button("Salvar Lançamento", use_container_width=True):
                    if descricao and valor > 0:
                        conn = conectar_banco()
                        cursor = conn.cursor()
                        cursor.execute("INSERT INTO financeiro (tipo, descricao, valor, data_registro, status, porcentagem_convenio) VALUES (?, ?, ?, ?, ?, ?)", (tipo, descricao, valor, data_registro.strftime("%d/%m/%Y"), status, pct_convenio))
                        conn.commit()
                        conn.close()
                        st.success("✅ Lançamento salvo com sucesso!")
                    else:
                        st.error("⚠️ Preencha a descrição e insira um valor maior que zero.")

elif st.session_state.pagina_atual == "Pacientes":
    renderizar_titulo("Cadastro de pacientes")
    st.write("Preencha as informações do paciente abaixo")
    with st.form("form_cadastro"):
        nome = st.text_input("Nome completo")
        col1, col2 = st.columns(2)
        with col1:
            cpf_digitado = st.text_input("CPF:", max_chars=14)
            telefone = st.text_input("Telefone: (61)")
        with col2:
            nascimento = st.date_input("Data de nascimento:", min_value=date(1900, 1, 1), max_value=date.today(), format="DD/MM/YYYY")
            convenio_cad = st.text_input("Convênio:")
            
        c1, c2, c3 = st.columns([1, 2, 1])
        with c2:
            botao_salvar = st.form_submit_button("Confirmar as informações", use_container_width=True)
        
        if botao_salvar:
            cpf_apenas_numeros = ''.join(filter(str.isdigit, cpf_digitado))
            if len(cpf_apenas_numeros) == 11:
                cpf_formatado = f"{cpf_apenas_numeros[:3]}.{cpf_apenas_numeros[3:6]}.{cpf_apenas_numeros[6:9]}-{cpf_apenas_numeros[9:]}"
                try:
                    conn = conectar_banco(); cursor = conn.cursor()
                    cursor.execute("INSERT INTO pacientes (nome, cpf, telefone, nascimento, convenio) VALUES (?, ?, ?, ?, ?)", (nome, cpf_formatado, telefone, nascimento.strftime("%d/%m/%Y"), convenio_cad))
                    conn.commit(); conn.close(); st.success(f"✅ Paciente {nome} salvo!")
                except sqlite3.IntegrityError: st.error("⚠️ CPF já cadastrado.")
            else: st.error("⚠️ CPF inválido.")

elif st.session_state.pagina_atual == "Prontuários":
    renderizar_titulo("Prontuários")
    st.markdown("<h3 style='text-align: center;'>Busque o paciente para adicionar o histórico clínico.</h3>", unsafe_allow_html=True)
    
    busca = st.text_input("Busque o paciente por nome ou CPF:")
    if busca:
        conn = conectar_banco(); cursor = conn.cursor()
        cursor.execute("SELECT id, nome, telefone FROM pacientes WHERE nome LIKE ? OR cpf LIKE ?", (f"%{busca}%", f"%{busca}%"))
        resultados = cursor.fetchall()
        conn.close()
        
        st.write(f"Foram encontrados {len(resultados)} resultado(s)")
        
        if resultados:
            for paciente in resultados:
                p_id, p_nome, p_tel = paciente[0], paciente[1], paciente[2]
                with st.container(border=True):
                    colA, colB = st.columns([3, 1])
                    colA.write(f"**{p_nome}**"); colB.write(f"telefone: {p_tel}")
                    
                st.write("")
                st.subheader("Adicionar evolução do paciente")
                with st.form(f"form_evo_{p_id}"):
                    c1, c2, c3, c4 = st.columns(4)
                    data_evo = c1.date_input("Data do procedimento", date.today(), format="DD/MM/YYYY")
                    dente_tratado = c2.text_input("Dente tratado")
                    odonto = c3.text_input("Odontometria (CRI, CRT)")
                    instru = c4.text_input("Instrumentação")
                    
                    c5, c6 = st.columns([2, 1])
                    curativo = c5.text_input("Curativo de Demora / Cimento Obturador")
                    radiografia = c6.file_uploader("Radiografia (Anexar)", type=["png", "jpg", "jpeg", "pdf"])
                    
                    descricao_evo = st.text_area("Observações adicionais (opcional):")
                    
                    c_btn1, c_btn2, c_btn3 = st.columns([1, 2, 1])
                    with c_btn2: salvar_evo = st.form_submit_button("Salvar registro do prontuário", use_container_width=True)
                    
                    if salvar_evo:
                        nome_arquivo = radiografia.name if radiografia else ""
                        
                        conn = conectar_banco(); cursor = conn.cursor()
                        cursor.execute("""
                            INSERT INTO prontuarios (paciente_id, data_registro, descricao, dente, odontometria, instrumentacao, curativo, radiografia) 
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (p_id, data_evo.strftime("%d/%m/%Y"), descricao_evo, dente_tratado, odonto, instru, curativo, nome_arquivo))
                        conn.commit(); conn.close(); st.success("Salvo com sucesso!"); st.rerun()

                st.write("---")
                st.subheader("📜 Histórico Clínico")
                conn = conectar_banco(); cursor = conn.cursor()
                cursor.execute("SELECT id, data_registro, descricao, dente, odontometria, instrumentacao, curativo, radiografia FROM prontuarios WHERE paciente_id = ? ORDER BY id DESC", (p_id,))
                historico = cursor.fetchall()
                conn.close()
                
                if historico:
                    for registro in historico:
                        reg_id, reg_data, reg_desc, r_dente, r_odonto, r_instru, r_curativo, r_radio = registro
                        with st.container(border=True):
                            st.write(f"**Data:** {reg_data} | **Dente:** {r_dente}")
                            st.write(f"**Odontometria:** {r_odonto} | **Instrumentação:** {r_instru}")
                            st.write(f"**Curativo/Cimento:** {r_curativo}")
                            if r_radio: st.write(f"📎 **Anexo:** {r_radio}")
                            if reg_desc: st.write(f"**Obs:** {reg_desc}")
                            
                            col_del, _ = st.columns([2, 8])
                            with col_del:
                                if st.button("🗑️ Excluir", key=f"del_{reg_id}", use_container_width=True):
                                    conn = conectar_banco(); cursor = conn.cursor()
                                    cursor.execute("DELETE FROM prontuarios WHERE id = ?", (reg_id,))
                                    conn.commit(); conn.close(); st.rerun()
                else:
                    st.info("Nenhum registro clínico salvo para este paciente ainda.")
                    
    st.markdown('<div class="quote-footer">Seu sorriso merece cuidado,<br>seu dente merece ser salvo!</div>', unsafe_allow_html=True)