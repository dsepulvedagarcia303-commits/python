import streamlit as st
import gasolina as gas

st.title("Calculadora de gasolina")
lat1, lon1 = gas.get_coords()
if lat1 is None or lon1 is None:
  st.info("Permite el acceso a la ubicación o espera un momento")
precio, distancia = gas.get_precio(lat1, lon1)
st.dataframe(precio, "Calle": {st.column_config.LinkColumn})
st.dataframe(distancia)
