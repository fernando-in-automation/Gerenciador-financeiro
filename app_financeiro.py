import streamlit as st
import pandas as pd
import os # Biblioteca para interagir com o sistema operativo (necessária para verificar o ficheiro)

# --- 1. ESTRUTURA E PERSISTÊNCIA DE DADOS ---
NOME_FICHEIRO_CSV = 'historico_financeiro.csv'

def carregar_dados():
    """Carrega dados do CSV para o session_state."""
    if os.path.exists(NOME_FICHEIRO_CSV):
        df = pd.read_csv(NOME_FICHEIRO_CSV)
        # Converte o DataFrame de volta para uma lista de dicionários para ser compatível com a nossa lógica
        return df.to_dict('records')
    else:
        return []

def guardar_dados():
    """Guarda os dados do session_state no CSV."""
    if st.session_state.despesas:
        df = pd.DataFrame(st.session_state.despesas)
        df.to_csv(NOME_FICHEIRO_CSV, index=False)
        st.success("💾 Dados salvos com sucesso!")

# Inicializa o session_state apenas uma vez
if 'dados_carregados' not in st.session_state:
    st.session_state.despesas = carregar_dados()
    st.session_state.renda_mensal = 2000.00 # Valor inicial
    st.session_state.dados_carregados = True
    
# --- FUNÇÕES ESSENCIAIS DE LÓGICA ---
# ... (O restante das funções de lógica e saldo permanecem as mesmas) ...
def calcular_totais():
    """Calcula e retorna os totais de despesas e o saldo."""
    # Nota: A renda precisa de ser guardada também no st.session_state
    total_despesas = sum(d['valor'] for d in st.session_state.despesas)
    saldo_atual = st.session_state.renda_mensal - total_despesas
    return total_despesas, saldo_atual

# --- FUNÇÕES DE INTERFACE (STREAMLIT) ---

def seccao_registro_renda():
    """Interface para definir o rendimento mensal."""
    st.header("1. 💰 Rendimento Mensal")
    
    # Campo de entrada de número
    nova_renda = st.number_input(
        "Insira o seu Rendimento Mensal (R$)", 
        min_value=0.0, 
        value=st.session_state.renda_mensal, 
        step=100.0,
        format="%.2f"
    )
    
    if nova_renda != st.session_state.renda_mensal:
        st.session_state.renda_mensal = nova_renda
        st.success(f"Rendimento atualizado para R$ {nova_renda:.2f}")

def seccao_registro_despesa():
    """Interface para adicionar despesas fixas e variáveis."""
    st.header("2. 💸 Registo de Despesas")
    
    # Define as categorias e tipos para os 'select boxes'
    categorias = ["Renda/Habitação", "Contas (Água/Luz/Internet)", "Transporte", "Alimentação", "Lazer", "Compras", "Outros"]
    tipos = ["FIXA", "VARIAVEL"]
    
    with st.form(key='despesa_form'):
        col1, col2 = st.columns(2)
        
        with col1:
            valor = st.number_input("Valor (R$)", min_value=0.01, format="%.2f")
            tipo = st.selectbox("Tipo de Despesa", tipos)
        
        with col2:
            descricao = st.text_input("Descrição (Ex: Renda, Supermercado)")
            categoria = st.selectbox("Categoria", categorias)
            
        adicionar_botao = st.form_submit_button(label='Adicionar Despesa')
        
        if adicionar_botao:
            if valor > 0 and descricao:
                # Adiciona a coluna MÊS/ANO para o histórico e relatórios futuros
                mes_ano = pd.to_datetime('today').strftime('%Y-%m') 
                nova_despesa = {
                    "tipo": tipo,
                    "valor": valor,
                    "descricao": descricao,
                    "categoria": categoria,
                    "mes_ano": mes_ano # NOVA COLUNA PARA HISTÓRICO
                }
                st.session_state.despesas.append(nova_despesa)
                guardar_dados() # CHAMAR A FUNÇÃO GUARDAR
                st.rerun() # Atualiza a página para mostrar os dados salvos
            else:
                st.error("Por favor, preencha o valor e a descrição.")

def seccao_visualizacao_saldo():
    """Mostra o saldo e o relatório em tempo real e por mês."""
    st.header("3. 📊 Saldo e Relatório por Mês")

    if not st.session_state.despesas:
        st.warning("Não há despesas registadas. Comece a adicionar para ver o saldo e os gráficos!")
        return
        
    df = pd.DataFrame(st.session_state.despesas)
    
    # Seletor de Mês (Permite ver o histórico!)
    meses_disponiveis = df['mes_ano'].unique()
    mes_selecionado = st.selectbox("Selecione o Mês para Análise", sorted(meses_disponiveis, reverse=True))

    # Filtra os dados apenas para o mês selecionado
    df_mes = df[df['mes_ano'] == mes_selecionado]
    
    # --- Cálculo e Exibição para o Mês Selecionado ---
    total_despesas_mes = df_mes['valor'].sum()
    saldo_atual = st.session_state.renda_mensal - total_despesas_mes
    
    colA, colB, colC = st.columns(3)
    colA.metric(label="Rendimento (Fixo)", value=f"R$ {st.session_state.renda_mensal:,.2f}")
    colB.metric(label=f"Despesas Totais ({mes_selecionado})", value=f"R$ {total_despesas_mes:,.2f}")
    
    if saldo_atual >= 0:
        delta_text = "Sobrou"
    else:
        delta_text = "Faltou"
        
    colC.metric(
        label="Saldo Final do Mês", 
        value=f"R$ {saldo_atual:,.2f}", 
        delta=delta_text,
        delta_color="normal" if saldo_atual >= 0 else "inverse"
    )
    
    # --- Relatório por Categoria ---
    st.subheader(f"Distribuição de Despesas ({mes_selecionado})")
    
    df_agrupado = df_mes.groupby('categoria')['valor'].sum().reset_index()
    df_agrupado.columns = ['Categoria', 'Valor Total']
    
    # Gráfico
    st.bar_chart(df_agrupado.set_index('Categoria'))
    
    # Tabela Detalhada
    st.subheader("Registo Detalhado")
    st.dataframe(df_mes[['descricao', 'tipo', 'categoria', 'valor']], hide_index=True)


# --- FUNÇÃO PRINCIPAL ---

def main():
    """Configuração principal do Streamlit App."""
    st.set_page_config(
        page_title="Gerenciador Financeiro Pessoal",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🌟 Meu Gerenciador Financeiro Pessoal")
    st.caption("Simples, intuitivo, com histórico e gráficos!")
    
    seccao_registro_renda()
    st.markdown("---")
    seccao_registro_despesa()
    st.markdown("---")
    seccao_visualizacao_saldo()

if __name__ == "__main__":
    main()