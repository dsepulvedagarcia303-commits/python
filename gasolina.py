import streamlit as st
from streamlit_js_eval import get_geolocation
import requests
import math

R = 6371
ubicacion = False

URL = "https://energia.serviciosmin.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestres"
PRECIOS = "ListaEESSPrecio"
GASOLINA = "Precio Gasolina 95 E5"
CALLE = "Dirección"
LAT = "Latitud"
LON = "Longitud (WGS84)"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def ordenar(lista1, lista2, lista3, lista4):
    lista1_1 = lista1.copy()
    lista2_1 = lista2.copy()
    lista3_1 = lista3.copy()
    lista4_1 = lista4.copy()
    n = len(lista1_1)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if lista1_1[j] > lista1_1[j + 1]:
                lista1_1[j], lista1_1[j + 1] = lista1_1[j + 1], lista1_1[j]
                lista2_1[j], lista2_1[j + 1] = lista2_1[j + 1], lista2_1[j]
                lista3_1[j], lista3_1[j + 1] = lista3_1[j + 1], lista3_1[j]
                lista4_1[j], lista4_1[j + 1] = lista4_1[j + 1], lista4_1[j]
    return lista1_1, lista2_1, lista3_1, lista4_1

@st.cache_data(ttl=1800)
def datos():
    respuesta = requests.get(URL, headers = headers, timeout=45)
    respuesta.raise_for_status()
    datos = respuesta.json()
    return datos
    
def get_coords():
    ubicacion = get_geolocation()
    if ubicacion:
        lat = ubicacion["coords"]["latitude"]
        lon = ubicacion["coords"]["longitude"]
        return lat, lon
    else:
        return None, None
    

def haversine(lat1, lon1, lat2, lon2):
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    lon1_rad = math.radians(lon1)
    lon2_rad = math.radians(lon2)
    inc_lat = lat2_rad - lat1_rad
    inc_lon = lon2_rad - lon1_rad
    a = math.sin(inc_lat/2)**2 + math.cos(lat1_rad)*math.cos(lat2_rad)*(math.sin(inc_lon/2)**2)
    d = 2*R*math.asin(math.sqrt(a))
    return round(d, 2)
    
def get_precio(lat1, lon1):
    lista = []
    distancia = []
    coords = []
    calles = []
    enlaces1 = []
    enlaces2 = []
    orden_precio = {"Precio": [], "Ubicación": [], "Distancia (km)": []}
    orden_distancia = {"Precio": [], "Ubicación": [], "Distancia (km)": []}
    direcciones = {"Ubicación por precio": [], "Ubicación por distancia": []}
    dp = direcciones["Ubicación por precio"]
    dd = direcciones["Ubicación por distancia"]
    estaciones = datos()[PRECIOS]
    for i in range(len(estaciones)):
        lat2 = float(estaciones[i][LAT].replace(",","."))
        lon2 = float(estaciones[i][LON].replace(",","."))
        d = haversine(lat1, lon1, lat2, lon2)
        if d <= 4:
            precio_str = estaciones[i][GASOLINA]
            calle = estaciones[i][CALLE]
            if precio_str != "":
                lista.append(float(precio_str.replace(",",".")))
                distancia.append(d)
                coords.append((lat2, lon2))
                calles.append(calle)
    lista_ordenada, distancia_ordenada, calles_ordenada, coords_ordenada = ordenar(lista, distancia, calles, coords)
    distancia_ordenada1, lista_ordenada1, calles_ordenada1, coords_ordenada1 = ordenar(distancia, lista, calles, coords)
    for i in range(len(calles_ordenada)):
        dp.append(calles_ordenada[i])
    for i in range(len(calles_ordenada1)):
        dd.append(calles_ordenada1[i])
    for i in range(len(coords_ordenada)):
        coord = coords_ordenada[i]              
        enlaces1.append("https://www.google.com/maps/dir/?api=1&destination=" + str(coord[0]) + "," + str(coord[1]))
    for i in range(len(coords_ordenada1)):
        coord = coords_ordenada1[i]              
        enlaces2.append("https://www.google.com/maps/dir/?api=1&destination=" + str(coord[0]) + "," + str(coord[1]))
    for i in range(len(lista_ordenada)):
        orden_precio["Precio"].append(lista_ordenada[i])
        orden_precio["Ubicación"].append(enlaces1[i])
        orden_precio["Distancia (km)"].append(distancia_ordenada[i])
    for i in range(len(distancia_ordenada1)):
        orden_distancia["Precio"].append(lista_ordenada1[i])
        orden_distancia["Ubicación"].append(enlaces2[i])
        orden_distancia["Distancia (km)"].append(distancia_ordenada1[i])
    return orden_precio, orden_distancia, direcciones

def litros_distancia(distancia):
    return distancia * 0.06

def distancia_litros(litros):
    return (100 * litros)/6

def litros_euro(litros, precio):
    return litros * precio
