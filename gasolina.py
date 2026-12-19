import streamlit as st
from streamlit_js_eval import get_geolocation
from geopy.geocoders import Nominatim
import requests

URL = "https://energia.serviciosmin.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestres"
PRECIOS = "ListaEESSPrecio"
GASOLINA = "Precio Gasolina 95 E5"
CALLE = "Dirección"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_cp():
    ubicacion = get_geolocation()
    if ubicacion:
        latitud = ubicacion["coords"]["latitude"]
        longitud = ubicacion["coords"]["longitude"]
        geolocator = Nominatim(user_agent="mi_app_cp_espana")
        coordenadas = str(latitud) + ", " + str(longitud)
        direccion = geolocator.reverse(coordenadas)
        datos_direccion = direccion.raw.get("address", {})
        cp = datos_direccion.get("postcode")
    return cp

@st.cache_data(ttl=1800)
def get_precio(cp):
    respuesta = requests.get(URL, headers = headers, timeout=45)
    respuesta.raise_for_status()
    datos = respuesta.json()                    # Hasta esta línea se extraen los datos actualizados de la página oficial
    contador = 0
    total = 0
    lista = []
    calles = []
    for i in datos[PRECIOS]:                    # Se usa un for para acceder a los precios de la gasolina según las gasolineras dentro 
        if i["C.P."] == str(cp):                # de la zona en la que te encuentres (por código postal). i["C.P."] es el código postal, etc.
            if i[GASOLINA] != "":
                p = float(i[GASOLINA].split(",")[0] + "." + i[GASOLINA].split(",")[1])
                c = i[CALLE]
                lista.append(p)
                calles.append(c)
                contador += 1                   # En resumen, el bucle for se encarga de recopilar los precios de cada gasolinera
                total += p                      # de la zona para hacer la media, al mismo tiempo que los añade una lista para
    media = round(total / contador, 3)          # sacar la más barata y la más cara del mismo tipo de gasolina. (95 E5)
    lista_nueva = lista
    lista_nueva.sort()
    barato = lista_nueva[0]
    caro = lista_nueva[-1]
    calle_barato = calles[lista.index(barato)]
    calle_caro = calles[lista.index(caro)]
    opcion = st.text_input("¿Quieres saber el precio medio, el más barato o el más caro de tu zona?")
    if opcion in ("barato", "el mas barato", "mas barato", "2", "la segunda", "segunda", "Barato", "El mas barato", "Mas barato", "Más barato", "más barato", "El más barato", "el más barato", "Segunda", "La segunda"):
        st.write("En", calle_barato, "la gasolina está a", barato, "eruos el litro")
        return barato, calle_barato
    elif opcion in ("caro", "el mas caro", "mas caro", "3", "la tercera", "tercera", "Caro", "El mas caro", "Mas caro", "Más caro", "más caro", "El más caro", "el más caro", "Tercera", "La tercera"):
        st.write("En", calle_caro, "la gasolina está a", caro, "eruos el litro")
        return caro, calle_caro
    else:
        st.write("El precio medio de la gasolina en tu zona es de", media, "euros el litro")
        return media

@st.cache_data(ttl=1800)
def get_media(cp):                              # Esta función es igual que la anterior solo que devuelve solo la media
    respuesta = requests.get(URL, headers = headers, timeout=45)
    respuesta.raise_for_status()
    datos = respuesta.json()
    contador = 0
    total = 0
    for i in datos[PRECIOS]:
        if i["C.P."] == str(cp):
            if i[GASOLINA] != "":
                p = float(i[GASOLINA].split(",")[0] + "." + i[GASOLINA].split(",")[1])
                contador += 1
                total += p
    media = round(total / contador, 3)
    return media

def litros_distancia(distancia):
    return distancia * 0.06

def distancia_litros(litros):
    return (100 * litros)/6

def coste_distancia(distancia, cp):
    return litros_distancia(distancia) * get_media(cp)

def litros_euro(litros, precio):
    return litros * precio
