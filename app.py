import streamlit as st
import math
from datetime import date
import plotly.graph_objects as go  # Biblioteca para o gráfico

# Configuração da página
st.set_page_config(page_title="Calculadora de IMC e BF", layout="centered")

# --- ADICIONAR IMAGEM DE FUNDO (URL) ---
url_da_imagem = "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/esportes/2022/Junho/06/corridax.png"

css_background = f"""
<style>
.stApp {{
    background-image: linear-gradient(rgba(255, 255, 255, 0.60), rgba(255, 255, 255, 0.60)), url("{url_da_imagem}");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    background-attachment: fixed;
}}
</style>
"""
st.markdown(css_background, unsafe_allow_html=True)

# --- FUNÇÕES DE CÁLCULO ---
def calcular_bf(genero, cintura, pescoco, altura_cm, quadril=0.0):
    """ Calcula o percentual de gordura corporal (BF%) usando a fórmula oficial da Marinha """
    try:
        if altura_cm <= 0 or pescoco <= 0 or cintura <= 0:
            return 0.0
        
        if genero == "Masculino":
            termo = cintura - pescoco
            if termo <= 1:
                return 0.0
            bf = 495 / (1.0324 - 0.19077 * math.log10(termo) + 0.15456 * math.log10(altura_cm)) - 450
        else:
            if quadril <= 0:
                return 0.0
            termo = cintura + quadril - pescoco
            if termo <= 1:
                return 0.0
            bf = 495 / (1.29579 - 0.35004 * math.log10(termo) + 0.22100 * math.log10(altura_cm)) - 450
            
        return max(0.0, min(bf, 60.0))
    except ValueError:
        return 0.0

# --- Título e Estilização ---
st.markdown("<h1 style='text-align: center;'>🏋️ RogFit</h1>", unsafe_allow_html=True)
st.markdown("<h2 style='text-align: center;'>Acompanhamento Físico</h2>", unsafe_allow_html=True)
st.markdown("---")

# --- Lógica da Data ---
data_atual = date.today()
data_formatada = data_atual.strftime("%d/%m/%Y")
st.info(f"📅 **Data da Consulta:** {data_formatada}")

# --- Entrada de Dados ---
col1, col2, col3 = st.columns(3)

with col1:
    nome_completo = st.text_input("Nome do Paciente:", value="Paciente")
    idade = st.number_input("Idade:", min_value=0, max_value=120, value=25)
    genero = st.selectbox("Gênero:", ["Feminino", "Masculino"])

with col2:
    peso = st.number_input("Peso (kg):", min_value=0.0, max_value=300.0, value=70.0, step=0.1)
    altura = st.number_input("Altura (m):", min_value=0.0, max_value=2.50, value=1.70, step=0.01)

with col3:
    circ_pesc = st.number_input("Circ. do pescoço (cm):", min_value=0.0, max_value=100.0, value=35.0, step=0.1)
    circ_cint = st.number_input("Circ. da cintura (cm):", min_value=0.0, max_value=200.0, value=80.0, step=0.1)    
    
    if genero == "Feminino":
        circ_quad = st.number_input("Circ. do quadril (cm):", min_value=0.0, max_value=200.0, value=100.0, step=0.1)
    else:
        circ_quad = 0.0

# --- Gerenciamento do Estado do Botão ---
if "calculado" not in st.session_state:
    st.session_state.calculado = False

# Botão principal dispara o cálculo e ativa a exibição permanente
if st.button("Calcular Diagnóstico", type="primary"):
    st.session_state.calculado = True

# --- Exibição dos Resultados (Persistente) ---
if st.session_state.calculado:
    st.markdown("### Resultado da Análise")
    
    if idade < 20:
        st.warning(f"⚠️ {nome_completo}, o cálculo de IMC para menores de 20 anos pode ser inconclusivo pelos parâmetros padrão da OMS.")
    
    altura_cm = altura * 100

    # Cálculos principais
    imc = peso / (altura ** 2) if altura > 0 else 0
    bf_porcentagem = calcular_bf(genero, circ_cint, circ_pesc, altura_cm, circ_quad)
    mg = peso * (bf_porcentagem / 100)
    mm = peso - mg
    
   # Exibição dos Resultados Básicos
    st.write(f"**Paciente:** {nome_completo} ({genero})")
    
    col_res1, col_res2 = st.columns(2)
    with col_res1:
        st.metric(label="IMC", value=f"{imc:.2f}")
        st.metric(label="Massa Magra", value=f"{mm:.2f} kg")
    with col_res2:
        st.metric(label="BF % (Gordura)", value=f"{bf_porcentagem:.2f}%")
        st.metric(label="Massa Gorda", value=f"{mg:.2f} kg")

    # --- GRÁFICO COMPARATIVO COM O IDEAL ---
    st.markdown("#### Mapeamento Comparativo (Atual vs. Limites Ideais)")
    
    # Definindo valores de referência médios ideais (Meio do caminho saudável)
    imc_ideal = 21.7  # Centro da faixa de 18.5 a 24.9
    bf_ideal = 22.5 if genero == "Feminino" else 15.0  # Centro das faixas saudáveis normais

    fig = go.Figure()

    # Barras do Paciente (Atual)
    fig.add_trace(go.Bar(
        name='Atual do Paciente',
        y=['Gordura Corporal (%)', 'IMC'],
        x=[bf_porcentagem, imc],
        orientation='h',
        marker_color='#1f77b4',
        text=[f"{bf_porcentagem:.1f}%", f"{imc:.1f}"],
        textposition='inside',
        insidetextanchor='end'
    ))

    # Barras do Parâmetro Ideal Médio
    fig.add_trace(go.Bar(
        name='Parâmetro Ideal (Médio)',
        y=['Gordura Corporal (%)', 'IMC'],
        x=[bf_ideal, imc_ideal],
        orientation='h',
        marker_color='#2ca02c',
        text=[f"{bf_ideal:.1f}%", f"{imc_ideal:.1f}"],
        textposition='inside',
        insidetextanchor='end'
    ))

    # Ajustes de Layout do Gráfico para combinar com a interface limpa
    fig.update_layout(
        barmode='group',
        height=240,
        margin=dict(l=20, r=20, t=10, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=True, gridcolor='rgba(200, 200, 200, 0.3)', range=[0, max(bf_porcentagem, imc, 35) + 5])
    )
    
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("---")

    st.markdown("#### Classificações:")

    # --- Lógica de Classificação IMC ---
    if 18.5 <= imc <= 24.9:
        st.success(f"✅ **IMC ({imc:.1f}):** Parabéns {nome_completo}, está na faixa de Peso Normal!")
    elif imc < 18.5:
        st.warning(f"🟡 **IMC ({imc:.1f}):** Atenção! Abaixo do peso ideal.")
    else:
        st.error(f"🔴 **IMC ({imc:.1f}):** Atenção! Acima do peso ideal (Sobrepeso/Obesidade).")

    # --- Lógica de Classificação BF% Dinâmica ---
    if genero == "Feminino":
        limite_baixo, limite_alto = 14.0, 31.0
    else:
        limite_baixo, limite_alto = 6.0, 24.0

    if limite_baixo <= bf_porcentagem <= limite_alto:
        st.success(f"✅ **Gordura Corporal ({bf_porcentagem:.1f}%):** Dentro da faixa saudável para o gênero {genero}.")
    elif bf_porcentagem < limite_baixo:
        st.warning(f"🟡 **Gordura Corporal ({bf_porcentagem:.1f}%):** Percentual de gordura excessivamente baixo.")
    else:
        st.error(f"🔴 **Gordura Corporal ({bf_porcentagem:.1f}%):** Percentual de gordura elevado (Acima de {limite_alto}%).")

# --- Rodapé ---
st.markdown("---")
st.caption("Desenvolvido para acompanhamento físico — Rogerio Moraes")

# Para rodar o código no navegador:
# streamlit run importstreamlit5.st.py
# streamlit run calculo_imc_st.py