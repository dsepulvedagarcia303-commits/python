import streamlit as st
import gasolina as gas

cp = gas.get_cp()

st.title("Calculadora de gasolina")

precio = gas.get_precio(cp)
st.write(gas.coste_distancia(st.number_input("Introduce la distancia (km) para calcular lo que te va a costar aproximadamente"), cp), "euros")
st.write(gas.distancia_litros(st.number_input("Escribe los litros para calcular la distancia para la que te da ")), "km")