import streamlit as st
from streamlit_js_eval import get_geolocation
from geopy.geocoders import Nominatim
import requests
import pandas as pd
import math

R = 6371

URL = "https://energia.serviciosmin.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestres"
PRECIOS = "ListaEESSPrecio"
GASOLINA = "Precio Gasolina 95 E5"
CALLE = "Dirección"
LAT = "Latitud"
LON = "Longitud (WGS84)"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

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
    return None, None

def haversine(lat1, lon1, lat2, lon2):
    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)
    lon1 = math.radians(lon1)
    lon2 = math.radians(lon2)
    inc_lat = lat2 - lat1
    inc_lon = lon2 - lon1
    a = math.sin(inc_lat/2)**2 + math.cos(lat1)*math.cos(lat2)*(math.sin(inc_lon/2)**2)
    d = 2*R*math.asin(math.sqrt(a))
    return d
    
def get_precio():
    lista = []
    calles = []
    coords = []
    lat1, lon1 = get_coords() 
    for i in datos()[PRECIOS]:
        lat2 = float(datos()[PRECIOS][i][LAT].replace(",","."))
        lon2 = float(datos()[PRECIOS][i][LON].replace(",","."))
        if haversine(lat1, lon1, lat2, lon2) <= 2:
            lista.append(float(datos()[PRECIOS][i][GASOLINA].replace(",",".")))
            calles.append(datos()[PRECIOS][i][CALLE])
            coords.append((lat2, lon2))
    for i in lista
    return lista, calles, coords

def litros_distancia(distancia):
    return distancia * 0.06

def distancia_litros(litros):
    return (100 * litros)/6

def coste_distancia(distancia, cp):
    return litros_distancia(distancia) * get_media(cp)

def litros_euro(litros, precio):
    return litros * precio
