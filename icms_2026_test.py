## Importando as bibliotecas
import geopandas as gpd
import pandas as pd
import folium
from shapely.geometry import Point
import schedule
import time

def autoexecucao():
    ## Definindo a base de dados
    path_pi = r'PI_Municipios_2024\PI_Municipios_2024.shp'
    url_sheet = r"https://docs.google.com/spreadsheets/d/e/2PACX-1vQW7XwmqWzZuEpVsqRnyH1e3-NAe1X4zT_xNuKEXG71hn9jS1e7P7SfvZHuDdy0DmQuRFWJ7SMILhBx/pub?output=csv"
    #Leitura de arquivos
    gdf_pi = gpd.read_file(path_pi)
    df_sheet = pd.read_csv(url_sheet)
    ##print(df_sheet.head())

    #Converter sistemas de Referência de Coordenadas (SRC ou CRS)
                                
    if gdf_pi.crs != 'EPSG:4326':
        gdf_pi = gdf_pi.to_crs(epsg=4326)
    ##print(gdf_pi.columns)

    ##Renomear a coluna Municipio do CSV
    df_sheet = df_sheet.rename(columns={'Município':'NM_MUN'})
    ##print(df_sheet.columns)

    ##JOIN TABELA GOOGLE SHEET COM SHAPELIMITES DO PIAUÍ
    gdf_join_pi = gdf_pi.merge(df_sheet, on='NM_MUN', how='left')
    print(gdf_join_pi.columns)

    ##Criar o mapa interativo
    mapa_icms = folium.Map(location=[-6.21, -42.27],zoom_start=6.7, width='100%', height='100vh',control_scale=True) #Mapa Brasil

    #Definir Estilo do mapa do indice de desmatamento
    def estilo(feature):
        valor = feature["properties"]["C.1 - Desmatamento aumentou ou diminuiu?"]

        if valor == "Aumentou":
            return {
                "fillColor": "red",
                "color": "black",
                "weight": 0.8,
                "fillOpacity": 0.7
            }

        elif valor == "Diminuiu":
            return {
                "fillColor": "green",
                "color": "black",
                "weight": 0.8,
                "fillOpacity": 0.7
            }

        else:
            return {
                "fillColor": "gray",
                "color": "black",
                "weight": 0.5,
                "fillOpacity": 0.4
            }

    ##Criar destaque ao passar o mause
    def destaque(feature):
        return {
            "weight": 3,
            "color": "yellow",
            "fillOpacity": 0.9
        }
    #Adicionar no mapa
    folium.GeoJson(
        gdf_join_pi,
        name="Desmatamento C1",
        style_function=estilo,
        highlight_function=destaque,
        tooltip=folium.GeoJsonTooltip(
            fields=['NM_MUN',
                'Nº do Processo SEI',
                'Status - Análise C.1',
                'C.1 -Analista CGEO',
                'Status - Análise C.2',
                'C.2 - Analista CGEO',
                'C.2 - Converge ou Diverge?'
    ],
            aliases=['Município:',
                'Processo SEI:',
                'Status C.1:',
                'Analista C.1:',
                'Status C.2:',
                'Analista C.2:',
                'Convergência C.2'
    ]
        )
    ).add_to(mapa_icms)

    ## Adicionar legenda
    from branca.element import Template, MacroElement

    legend_html = """
    {% macro html(this, kwargs) %}
    <div style="
        position: Fixed; 
        bottom: 40px;
        left: 20px;
        transform: translateX(-05%);
        width: 200px;
        height: 80px;
        background-color: white;
        border:2px solid grey;
        z-index:9999;
        font-size:14px;
        padding: 10px;
    ">
    <b>Índice de Desmatamento</b><br>
    <i style="background:red;width:15px;height:15px;float:left;margin-right:8px;"></i>Aumentou<br>
    <i style="background:green;width:15px;height:15px;float:left;margin-right:8px;"></i>Diminuiu<br>
    </div>
    {% endmacro %}
    """

    macro = MacroElement()
    macro._template = Template(legend_html)
    mapa_icms.get_root().add_child(macro)

    # Adicionando um TÍTULO ao mapa usando HTML
    title_html = """
    <div style="
        position: fixed; 
        top: 15px; 
        left: 50%; 
        transform: translateX(-50%);
        z-index: 9999;
        font-size: 18px;
        font-weight: bold;
        background-color: rgba(255, 255, 255, 0.8);
        padding: 8px 20px;
        border-radius: 6px;
        box-shadow: 2px 2px 6px rgba(0,0,0,0.3);
    ">
    Monitor do Índice de Desmatamento ICMS - 2026
    </div>
    """
    mapa_icms.get_root().html.add_child(folium.Element(title_html))

    ## Inserir logo CGEO
    logo_CGEO = """
    <div style="
        position: fixed;
        top: 15px;
        right: 20px;
        z-index: 9999;
        background-color: rgba(255,255,255,0.85);
        padding: 6px 10px;
        border-radius: 8px;
        box-shadow: 2px 2px 6px rgba(0,0,0,0.3);
    ">
        <img src="LOGO_CGEO.png.png" width="120px">
    </div>
    """

    mapa_icms.get_root().html.add_child(folium.Element(logo_CGEO))

    ## Inserir logo SEMARH
    logo_SEMAR = """
    <div style="
        position: fixed;
        top: 15px;
        right: 170px;
        z-index: 9999;
        background-color: rgba(255,255,255,0.85);
        padding: 6px 10px;
        border-radius: 8px;
        box-shadow: 2px 2px 6px rgba(0,0,0,0.3);
    ">
        <img src="LOGO_SEMARH.png.png" width="120px">
    </div>
    """

    mapa_icms.get_root().html.add_child(folium.Element(logo_SEMAR))

    ## Inserir roza dos ventos
    roza_html = """
    <div style="
        position: fixed;
        top: 100px;
        right: 20px;
        z-index: 9999;
        background-color: rgba(255,255,255,0.0);
        padding: 6px 10px;
        border-radius: 8px;
        box-shadow: 2px 2px 6px rgba(0,0,0,0.0);
    ">
        <img src="Rosa_dos_Ventos.svg.png" width="120px">
    </div>
    """

    mapa_icms.get_root().html.add_child(folium.Element(roza_html))
    mapa_icms.save('mapa_icms_teste.html')
    mapa_icms.save("index.html")
while True:
    autoexecucao()
    time.sleep(600)  
    
