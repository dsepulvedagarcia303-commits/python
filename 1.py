import streamlit as st
import gasolina as gas

st.title("Calculadora de gasolina")
precio, distancia = gas.get_precio()
st.table(precio)
st.table(distancia)
