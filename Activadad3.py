import pandas as df
import matplotlib.pyplot as met
from statsmodels.tsa.seasonal import seasonal_decompose 
#aclaracion para uso del archivo primero modificar esta ruta y tener instalado las librerias de pandas, statsmodels, matplotlib
ruta = ""
xml = df.read_excel(ruta)

def diasXMl(rowmin, rowmax, colum, xml):
    days = 0
    difrows = rowmax - rowmin
    for i in range(difrows):
        valor = xml[colum][rowmin] 
        #print(valor)
        days = valor.day + days
        rowmin = rowmin + 1
    return days

def esta_entre(valor, limite_inferior, limite_superior):
    if int(limite_inferior) <= int(valor) <= int(limite_superior):
        return True
    else:
        return False

def Validatipo_int (num):
    if num.isdigit() == False:
        print("Solo se reciben Valores Númericos del (0 al 9)")
        return False
    elif num.isdigit() == True and esta_entre(num,0,9):
        return True
    else:
        print("No esta dentro del rango (0 y 9)")
        return False

def grafica(xmls, num, ANUAL =0):
    match num:
        case 1:
            met.figure(figsize=(10,6))
            met.scatter(xmls['Dias'], xmls['Tasa de cambio representativa del mercado (TRM)'], color='blue', label='Datos reales')
            met.plot(xmls['Dias'], xmls['Y_pred'], color='red', linewidth=2, label='Línea de regresión')
            met.title('Modelo de Regresión Lineal - Últimos días seleccionados', fontsize=14)
            met.xlabel('Días (X)', fontsize=12)
            met.ylabel('Tasa de cambio representativa del mercado (TRM)', fontsize=12)
            met.legend()
            met.grid(True)
            met.show()
        case 2:
            descomposicion = seasonal_decompose(ANUAL, model='additive', period=1)
            tendencia = descomposicion.trend
            estacional = descomposicion.seasonal
            residuo = descomposicion.resid
            # Datos diarios con regresión
            met.figure(figsize=(12,6))
            met.plot(xmls['Fecha'], xmls['Tasa de cambio representativa del mercado (TRM)'],marker='o', linestyle='-', label='Datos reales')
            met.plot(xmls['Fecha'], xmls['Y_pred'], color='red', linestyle='--', label='Regresión lineal')
            met.title('Serie Diaria 2011-2020 con Regresión')
            met.xlabel('Fecha')
            met.ylabel('TRM')
            met.grid(True)
            met.legend()
            met.show()
            # Descomposición anual toco separadas por que en una pantalla menor a 15 pulgadas se fe todo apeñuzcado
            met.figure(figsize=(12,8))
            met.subplot(4,1,1)
            met.plot(ANUAL.index, ANUAL.values, marker='o', linestyle='-')
            met.title("Serie Anual Promedio")
            met.grid(True)
            met.subplot(4,1,2)
            met.plot(ANUAL.index, tendencia, marker='o', color='orange')
            met.title("Tendencia")
            met.grid(True)
            met.subplot(4,1,3)
            met.plot(ANUAL.index, estacional, marker='o', color='green')
            met.title("Estacional")
            met.grid(True)
            met.subplot(4,1,4)
            met.plot(ANUAL.index, residuo, marker='o', color='red')
            met.title("Irregular")
            met.xlabel("Año")
            met.grid(True)
            met.tight_layout()
            met.show()

def punto1():
    print("Para calcular la regresion linea primero tomamos el XML y lo manejamos sacando la siguiente formula \nY=b0 +b1X \n")
    print("b Sub 0 es columna B del insumo que es el la tasa representativa del cambio ")
    print("b sub 1 es la columna B mirando como aumenta por cada valor de la cumna de A ")
    print("Cuantos datos desea leer desde la ultima fila ? ")
    rango = input().strip()
    while int(rango) == False:
        print("Solo se reciben Valores Númericos")
        rango = input().strip()
    
    maxRow, maxColumns = xml.shape
    minRows =  maxRow -int(rango)
    xml2 = xml.iloc[minRows:maxRow].copy()
    sumaY = xml2['Tasa de cambio representativa del mercado (TRM)'].sum()
    xml2["Fecha"] = df.to_datetime(xml2["Fecha"])
    fecha_inicial = xml2["Fecha"].iloc[0]
    xml2["Dias"] = (xml2["Fecha"] - fecha_inicial).dt.days
    sumaX = xml2["Dias"].sum()
    xml2["XY"] = xml2["Dias"] * xml2["Tasa de cambio representativa del mercado (TRM)"]
    sumaXY = xml2["XY"].sum()
    xml2["X2"] = xml2["Dias"] ** 2
    sumaX2 = xml2["X2"].sum()
    xml2["Y2"] = xml2["Tasa de cambio representativa del mercado (TRM)"] ** 2
    sumaY2 = xml2["Y2"].sum()
    
    ##sumaX = diasXMl(minRows,maxRow,'Fecha',xml2)## revisar en tutorias con el profesor
    #SumaX = xml['Fecha'].sum()
    #print(sumaY, "Esto es la suma de todas las culmas de Y")
    b1 = (int(rango) * sumaXY-(sumaX)*(sumaY))/(int(rango)*sumaX2-(pow(sumaX,2)))
    b0 = (sumaY - b1 * sumaX) / int(rango)
    xml2['Y_pred'] = b0 + b1 * xml2['Dias']
    numeradorP = (int(rango) * sumaXY) -(sumaX*sumaY)
    denominadorP = ((int(rango) * sumaX2 - pow(sumaX, 2)) * (int(rango) * sumaY2 - pow(sumaY, 2))) ** 0.5
    Correlacion = numeradorP / denominadorP if denominadorP != 0 else 0
    print("El valor de b sub 1 es ",b1,"\n El valor de b suv cero es",b0)
    print("la Formula quedaria  Y = ",b0 ,"+", b1,"X")
    print("El valor de correlacion de pearson es ", Correlacion)
    print(f"la formula es Y = {b1:.4f}X + {b0:.4f}")
    grafica(xml2,1)

def Series_Tiempo():
    xml2 = xml.copy()
    xml2['Fecha'] = df.to_datetime(xml2['Fecha'])
    xml2 = xml2[(xml2["Fecha"].dt.year >= 2011) & (xml2['Fecha'].dt.year <= 2020)]
    xml2['Año'] = xml2["Fecha"].dt.year
    valorAnual = xml2.groupby('Año')['Fecha'].mean()
    maxRow = len(xml2)
    sumaY = xml2['Tasa de cambio representativa del mercado (TRM)'].sum()
    xml2["Fecha"] = df.to_datetime(xml2["Fecha"])
    fecha_inicial = xml2["Fecha"].iloc[0]
    xml2["Dias"] = (xml2["Fecha"] - fecha_inicial).dt.days
    sumaX = xml2["Dias"].sum()
    xml2["XY"] = xml2["Dias"] * xml2["Tasa de cambio representativa del mercado (TRM)"]
    sumaXY = xml2["XY"].sum()
    xml2["X2"] = xml2["Dias"] ** 2
    sumaX2 = xml2["X2"].sum()
    xml2["Y2"] = xml2["Tasa de cambio representativa del mercado (TRM)"] ** 2
    sumaY2 = xml2["Y2"].sum()
    b1 = (maxRow * sumaXY-(sumaX)*(sumaY))/(maxRow*sumaX2-(pow(sumaX,2)))
    b0 = (sumaY - b1 * sumaX) /maxRow
    xml2['Y_pred'] = b0 + b1 * xml2['Dias']
    numeradorP = (maxRow * sumaXY) -(sumaX*sumaY)
    denominadorP = ((maxRow * sumaX2 - pow(sumaX, 2)) * (maxRow * sumaY2 - pow(sumaY, 2))) ** 0.5
    Correlacion = numeradorP / denominadorP if denominadorP != 0 else 0
    print("El valor de b sub 1 es ",b1,"\n El valor de b suv cero es",b0)
    print("la Formula quedaria  Y = ",b0 ,"+", b1,"X")
    print("El valor de correlacion de pearson es ", Correlacion)
    print(f"la formula es Y = {b1:.4f}X + {b0:.4f}")
    grafica(xml2,2,valorAnual)

def punto3():
    xml2 = xml.copy()
    xml2['Fecha'] = df.to_datetime(xml2['Fecha'])
    # Definir las décadas
    decadas = [(1991,2000), (2001,2010), (2011,2020)]
    resultados = {}
    for inicio, fin in decadas:
        df_decada = xml2[(xml2['Fecha'].dt.year >= inicio) & (xml2['Fecha'].dt.year <= fin)].copy()
        if df_decada.empty:
            continue
        df_decada['Año'] = df_decada['Fecha'].dt.year
        # Promedio anual
        valorAnual = df_decada.groupby('Año')['Tasa de cambio representativa del mercado (TRM)'].mean()
        # Regresión lineal usando días desde el primer registro de la década
        fecha_inicial = df_decada['Fecha'].iloc[0]
        df_decada['Dias'] = (df_decada['Fecha'] - fecha_inicial).dt.days
        maxRow = len(df_decada)
        sumaX = df_decada['Dias'].sum()
        sumaY = df_decada['Tasa de cambio representativa del mercado (TRM)'].sum()
        sumaXY = (df_decada['Dias'] * df_decada['Tasa de cambio representativa del mercado (TRM)']).sum()
        sumaX2 = (df_decada['Dias']**2).sum()
        sumaY2 = (df_decada['Tasa de cambio representativa del mercado (TRM)']**2).sum()
        
        # Pendiente e intercepto
        b1 = (maxRow * sumaXY - sumaX * sumaY) / (maxRow * sumaX2 - sumaX**2)
        b0 = (sumaY - b1 * sumaX) / maxRow
        df_decada['Y_pred'] = b0 + b1 * df_decada['Dias']
        
        # Coeficiente de Pearson
        numeradorP = (maxRow * sumaXY) - (sumaX * sumaY)
        denominadorP = ((maxRow * sumaX2 - sumaX**2) * (maxRow * sumaY2 - sumaY**2))**0.5
        Correlacion = numeradorP / denominadorP if denominadorP != 0 else 0
        
        # Descomposición anual
        valorAnual.index = df.to_datetime(valorAnual.index, format='%Y')
        descomposicion = seasonal_decompose(valorAnual, model='additive', period=1)
        
        # Guardar resultados
        resultados[f"{inicio}-{fin}"] = {
            'serie_anual': valorAnual,
            'b0': b0,
            'b1': b1,
            'correlacion': Correlacion,
            'tendencia': descomposicion.trend,
            'estacional': descomposicion.seasonal,
            'irregular': descomposicion.resid,
            'df_decada': df_decada
        }
        met.figure(figsize=(12,6))
        met.plot(df_decada['Fecha'], df_decada['Tasa de cambio representativa del mercado (TRM)'],marker='o', linestyle='-', label='Datos reales')
        met.plot(df_decada['Fecha'], df_decada['Y_pred'], linestyle='--', color='red', label='Regresión lineal')
        met.title(f'Serie TRM {inicio}-{fin}')
        met.xlabel('Fecha')
        met.ylabel('TRM')
        met.grid(True)
        met.legend()
        met.show()
        # Graficar descomposición anual
        met.figure(figsize=(12,8))
        met.subplot(4,1,1)
        met.plot(valorAnual.index, valorAnual.values, marker='o', linestyle='-')
        met.title(f'Serie Anual Promedio {inicio}-{fin}')
        met.grid(True)
        met.subplot(4,1,2)
        met.plot(descomposicion.trend.index, descomposicion.trend.values, marker='o', color='orange')
        met.title('Tendencia')
        met.grid(True)
        met.subplot(4,1,3)
        met.plot(descomposicion.seasonal.index, descomposicion.seasonal.values, marker='o', color='green')
        met.title('Estacional')
        met.grid(True)
        met.subplot(4,1,4)
        met.plot(descomposicion.resid.index, descomposicion.resid.values, marker='o', color='red')
        met.title('Irregular')
        met.xlabel('Año')
        met.grid(True)
        met.tight_layout()
        met.show()
        
        print(f"Década {inicio}-{fin}: y = {b1:.4f}X + {b0:.4f}, Correlación Pearson = {Correlacion:.4f}")
    
    return resultados

def bucles(num1):
    if Validatipo_int(num1)!= True:
            while dato == False:
                num1 = input("").strip()
                dato = Validatipo_int(num1)
            return True
    else:
        return True

def Inicio():
    Bandera = False 
    print("Bienvenido al inicio de la la actividad 3 de Areandina \n")
    print("Esto esta Realizado por Daniel Vanegas \n")
    while Bandera == False:
        print("¿Qué desea Realizar ? se reciven solo numeros \n")
        print("1) Regresion Lineal, Coeficiente de realacion de Pearson, Ecuacion 'Y = ax +b ' y Grafica modelada")
        print("2) Analisis Por serie de tiempo, Graficar la serie, Analizar a qué componente (tendencia, cíclico, estacional o irregular) obedece cada año, regresison lineal")
        print("3) Realizar un análisis de series de tiempo por décadas (1991 a 2000), (2001 a 2010), (2010 a 2020).")
        print("9) Salir ")
        Accion = input("").strip()
        if bucles(Accion) == True:
            match int(Accion):
                case 1:
                    punto1()
                case 2:
                    Series_Tiempo()
                case 3:
                    punto3()
                case 9:
                    Bandera = True


Inicio()
