import pygame

pygame.init()
VENTANA_ANCHO = 1100
VENTANA_ALTO = 750
ventana = pygame.display.set_mode((VENTANA_ANCHO, VENTANA_ALTO)) 
pygame.display.set_caption("Tres en línea (Árbol Estático y Expansión Controlada)")

# Inicialización de fuente
try:
    FONT_NORMAL = pygame.font.SysFont('Arial', 16)
    FONT_GRANDE = pygame.font.SysFont('Arial', 20)
    FONT_PEQUEÑA = pygame.font.SysFont('Arial', 12)
except:
    FONT_NORMAL = pygame.font.Font(None, 20)
    FONT_GRANDE = pygame.font.Font(None, 24)
    FONT_PEQUEÑA = pygame.font.Font(None, 14)

# Carga de imágenes
try:
    fondo = pygame.image.load('static/tictactoe_background.png')
    circulo = pygame.image.load('static/circle.png')
    equis = pygame.image.load('static/x.png')
except pygame.error as e:
    print(f"Error cargando imágenes: {e}. Asegúrate de que los archivos existan en la carpeta 'static'.")
    pygame.quit()
    exit()

# Escalado de imágenes
fondo = pygame.transform.scale(fondo, (450, 450))
circulo = pygame.transform.scale(circulo, (125, 125))
equis = pygame.transform.scale(equis, (125, 125))

# Posiciones de cada celda para el tablero principal
matriz = [[(40, 50), (165, 50), (290, 50)],
          [(40, 175), (165, 175), (290, 175)],
          [(40, 300), (165, 300), (290, 300)]]

# Tablero lógico y variables de control
tablero = [['', '', ''],
           ['', '', ''],
           ['', '', '']]

turno = 'X' 
finalizar = False
clock = pygame.time.Clock()

# --- Estructura para el Árbol Estático y la Ruta Real ---
# Formato: {profundidad: [(tablero, padre_index), ...], ...}
arbol_niveles = {} 
# Almacena el índice de la jugada tomada en cada nivel: [indice_jugada_tomada, indice_jugada_tomada, ...]
ruta_jugada_real = [] 

# --- 2. Funciones de Dibujo y Árbol ---

def mostrar_tablero():
    ventana.blit(fondo, (0, 0))
    for fila in range(3):
        for columna in range(3):
            if tablero[fila][columna] == 'X':
                ventana.blit(equis, matriz[fila][columna])
            elif tablero[fila][columna] == 'O': 
                ventana.blit(circulo, matriz[fila][columna])

# Función para generar UNA SOLA CAPA de movimientos (el siguiente turno)
def generar_siguiente_capa(tablero_base, jugador_actual, profundidad_padre, padre_index):
    
    # Esta es la profundidad donde se añadirán los nuevos tableros (e.g., Nivel 1)
    nueva_profundidad = profundidad_padre + 1 
    
    if nueva_profundidad not in arbol_niveles:
        arbol_niveles[nueva_profundidad] = []
    
    # Limpiamos las ramas si ya existían para este nivel, ya que solo queremos las ramas
    # que provienen del tablero padre (la jugada real actual).
    if nueva_profundidad > len(ruta_jugada_real):
        arbol_niveles[nueva_profundidad] = []
    
    
    for f in range(3):
        for c in range(3):
            if tablero_base[f][c] == '':
                
                tablero_simulado = [fila[:] for fila in tablero_base]
                tablero_simulado[f][c] = jugador_actual
                
                # Añadir el tablero resultante y el índice del padre
                arbol_niveles[nueva_profundidad].append((tablero_simulado, padre_index))
                    
# Dibuja el árbol estático y resalta la ruta real
def dibujar_arbol_niveles():
    
    # 1. Parámetros de Dibujo
    POS_X_BASE = 480
    POS_Y_BASE = 50
    ESPACIO_Y_NIVEL = 120 
    ESPACIO_X_TABLERO = 65 
    TAMANO_TABLERO_RAMA = 50
    
    COLOR_FONDO = (0, 0, 0)
    COLOR_BORDE_NORMAL = (100, 100, 100)
    COLOR_BORDE_RUTA = (0, 255, 0) # Verde para la ruta elegida
    COLOR_CONECTOR_RUTA = (0, 150, 0)

    # Limpiar el área del historial
    pygame.draw.rect(ventana, COLOR_FONDO, (450, 0, VENTANA_ANCHO - 450, VENTANA_ALTO)) 
    
    if finalizar:
        return
        
    # Escalado de imágenes para los mini-tableros
    circulo_hist = pygame.transform.scale(circulo, (15, 15))
    equis_hist = pygame.transform.scale(equis, (15, 15))
    
    # Índice del tablero actual en el árbol (para conectar las ramas futuras)
    indice_ruta_padre = 0
    
    # Determinar hasta qué profundidad dibujar
    max_dibujar = max(arbol_niveles.keys()) if arbol_niveles else 0

    # 2. Iterar sobre cada nivel (profundidad) en el árbol
    for profundidad in range(max_dibujar + 1):
        if profundidad not in arbol_niveles:
            continue
            
        lista_tableros = arbol_niveles[profundidad]
        y_pos_nivel = POS_Y_BASE + profundidad * ESPACIO_Y_NIVEL
        
        # Etiqueta del nivel
        if profundidad == 0:
             texto_titulo = "Nivel 0: Inicio"
        else:
             # Modificación aquí para usar MAX y MIN
             jugador_nivel = 'Max' if profundidad % 2 == 1 else 'Min'
             texto_titulo = f"Nivel {profundidad}: {len(lista_tableros)} Opciones de {jugador_nivel}"
             
        texto_surface = FONT_GRANDE.render(texto_titulo, True, (255, 255, 255))
        ventana.blit(texto_surface, (POS_X_BASE, y_pos_nivel - 30))
        
        
        indice_ruta_actual = -1 
        
        # Iterar sobre los tableros en el nivel
        for index, (estado_tablero, padre_index) in enumerate(lista_tableros):
            
            x_pos = POS_X_BASE + index * ESPACIO_X_TABLERO
            
            # 3. Lógica de Resaltado de la ruta jugada
            es_ruta_real = False
            
            # El Nivel 0 siempre es parte de la ruta
            if profundidad == 0:
                es_ruta_real = True
                indice_ruta_actual = index
            
            # Si la jugada real ha ocurrido hasta este nivel
            elif profundidad > 0 and profundidad <= len(ruta_jugada_real):
                
                # Verificar si el índice de este tablero es el que se tomó en la jugada real
                if index == ruta_jugada_real[profundidad - 1]:
                    es_ruta_real = True
                    indice_ruta_actual = index
                        
            COLOR_BORDE = COLOR_BORDE_RUTA if es_ruta_real else COLOR_BORDE_NORMAL
            
            # --- Dibujo del conector (RAMA) ---
            if profundidad > 0:
                 
                 # Si este tablero es parte de la ruta O si su padre fue el tablero resaltado del nivel anterior
                 if es_ruta_real or padre_index == indice_ruta_padre:
                    
                    x_pos_padre = POS_X_BASE + padre_index * ESPACIO_X_TABLERO
                    y_pos_padre = y_pos_nivel - ESPACIO_Y_NIVEL + TAMANO_TABLERO_RAMA + 2
                    
                    COLOR_RAMA = COLOR_CONECTOR_RUTA if es_ruta_real else COLOR_BORDE_NORMAL
                    pygame.draw.line(ventana, COLOR_RAMA, 
                                    (x_pos_padre + TAMANO_TABLERO_RAMA / 2, y_pos_padre), 
                                    (x_pos + TAMANO_TABLERO_RAMA / 2, y_pos_nivel), 1)

            # --- Lógica de Dibujo del Mini-Tablero ---
            tamano = TAMANO_TABLERO_RAMA
            tamano_celda_historial = tamano / 3

            # 1. Borde (resaltado)
            grosor_borde = 3 if es_ruta_real else 1
            pygame.draw.rect(ventana, COLOR_BORDE, (x_pos - 3, y_pos_nivel - 3, tamano + 6, tamano + 6), grosor_borde)

            # 2. Líneas internas
            for i in range(1, 3):
                pygame.draw.line(ventana, COLOR_BORDE_NORMAL, (x_pos, y_pos_nivel + i * tamano_celda_historial), (x_pos + tamano, y_pos_nivel + i * tamano_celda_historial), 1)
                pygame.draw.line(ventana, COLOR_BORDE_NORMAL, (x_pos + i * tamano_celda_historial, y_pos_nivel), (x_pos + i * tamano_celda_historial, y_pos_nivel + tamano), 1)

            # 3. Marcas (X u O)
            for f in range(3):
                for c in range(3):
                    x_marca = x_pos + c * tamano_celda_historial + 2
                    y_marca = y_pos_nivel + f * tamano_celda_historial + 2
                    
                    if estado_tablero[f][c] == 'X':
                        ventana.blit(equis_hist, (x_marca, y_marca))
                    elif estado_tablero[f][c] == 'O':
                        ventana.blit(circulo_hist, (x_marca, y_marca))
            
            # Etiqueta
            texto_indice = f"[{index + 1}]"
            texto_surface = FONT_PEQUEÑA.render(texto_indice, True, COLOR_BORDE)
            ventana.blit(texto_surface, (x_pos + tamano/2 - 10, y_pos_nivel + tamano + 2))
        
        # Si la ruta real ha avanzado a este nivel, actualiza el índice del padre para el siguiente ciclo
        if indice_ruta_actual != -1:
            indice_ruta_padre = indice_ruta_actual


# Función auxiliar para encontrar el índice de un tablero en un nivel del árbol (dinámico)
def obtener_indice_jugada(tablero_buscado, nivel_profundidad):
    if nivel_profundidad not in arbol_niveles:
        return -1
    
    # Compara el tablero buscado con todos los tableros en el nivel
    for index, (tablero_arbol, _) in enumerate(arbol_niveles[nivel_profundidad]):
        if tablero_arbol == tablero_buscado:
            return index
    return -1

# --- 3. Funciones de Lógica de Juego (Minimax) ---
# Se incluyen las funciones Minimax nuevamente para la integridad del código.

def finalizar_juego():
    for i in range(3):
        if tablero[i][0] == tablero[i][1] == tablero[i][2] != '':
            return True
        if tablero[0][i] == tablero[1][i] == tablero[2][i] != '':
            return True
    if tablero[0][0] == tablero[1][1] == tablero[2][2] != '':
        return True
    if tablero[0][2] == tablero[1][1] == tablero[2][0] != '':
        return True
    return False

def tablero_lleno():
    for fila in range(3):
        for columna in range(3):
            if tablero[fila][columna] == '':
                return False
    return True

def evaluar(tablero_actual):
    for i in range(3):
        # Maximizador (X) gana
        if tablero_actual[i][0] == tablero_actual[i][1] == tablero_actual[i][2] != '':
            return 10 if tablero_actual[i][0] == 'X' else -10 
        # Maximizador (X) gana
        if tablero_actual[0][i] == tablero_actual[1][i] == tablero_actual[2][i] != '':
            return 10 if tablero_actual[0][i] == 'X' else -10
    # Maximizador (X) gana
    if tablero_actual[0][0] == tablero_actual[1][1] == tablero_actual[2][2] != '':
        return 10 if tablero_actual[0][0] == 'X' else -10
    # Maximizador (X) gana
    if tablero_actual[0][2] == tablero_actual[1][1] == tablero_actual[2][0] != '':
        return 10 if tablero_actual[0][2] == 'X' else -10
    return 0

def minimax(tablero_actual, profundidad, es_maximizador):
    puntuacion = evaluar(tablero_actual)
    if puntuacion == 10:
        return puntuacion - profundidad
    if puntuacion == -10:
        return puntuacion + profundidad
    if tablero_lleno():
        return 0

    if es_maximizador: 
        mejor_puntuacion = -float('inf')
        for i in range(3):
            for j in range(3):
                if tablero_actual[i][j] == '':
                    tablero_actual[i][j] = 'X'
                    puntuacion = minimax(tablero_actual, profundidad + 1, False)
                    tablero_actual[i][j] = ''
                    mejor_puntuacion = max(mejor_puntuacion, puntuacion)
        return mejor_puntuacion
    else: 
        mejor_puntuacion = float('inf')
        for i in range(3):
            for j in range(3):
                if tablero_actual[i][j] == '':
                    tablero_actual[i][j] = 'O'
                    puntuacion = minimax(tablero_actual, profundidad + 1, True)
                    tablero_actual[i][j] = ''
                    mejor_puntuacion = min(mejor_puntuacion, puntuacion)
        return mejor_puntuacion

def mejor_movimiento():
    mejor_valor = float('inf')
    mejor_fila, mejor_columna = -1, -1

    for i in range(3):
        for j in range(3):
            if tablero[i][j] == '':
                tablero[i][j] = 'O'
                valor_movimiento = minimax(tablero, 0, True)
                tablero[i][j] = ''
                
                if valor_movimiento < mejor_valor:
                    mejor_valor = valor_movimiento
                    mejor_fila, mejor_columna = i, j
    return mejor_fila, mejor_columna
# --- 4. Bucle Principal ---

# Generar el árbol estático inicial (Nivel 0 y Nivel 1: las 9 jugadas iniciales de Max)
generar_siguiente_capa([['', '', ''], ['', '', ''], ['', '', '']], 'X', 0, 0)
arbol_niveles[0] = [([['', '', ''], ['', '', ''], ['', '', '']], -1)] # Nivel 0

while not finalizar:
    clock.tick(30)
    
    # 1. Lógica del Jugador Humano (Max, 'X')
    if turno == 'X' and not finalizar:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                finalizar = True
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouseX, mouseY = event.pos
                if (40 <= mouseX < 415) and (50 <= mouseY < 425):
                    fila = (mouseY - 50) // 125
                    columna = (mouseX - 40) // 125
                    
                    if 0 <= fila < 3 and 0 <= columna < 3:
                        if tablero[fila][columna] == '':
                            tablero[fila][columna] = 'X'
                            
                            nueva_profundidad = len(ruta_jugada_real) + 1
                            indice_jugada = obtener_indice_jugada([f[:] for f in tablero], nueva_profundidad)
                            
                            if indice_jugada != -1:
                                ruta_jugada_real.append(indice_jugada)
                                
                                # GENERAR DINÁMICAMENTE la siguiente capa (opciones de Min)
                                generar_siguiente_capa([f[:] for f in tablero], 'O', nueva_profundidad, indice_jugada)
                            
                            if finalizar_juego() or tablero_lleno():
                                finalizar = True
                            else:
                                turno = 'O'

    # 2. Lógica del Jugador IA (Min, 'O')
    elif turno == 'O' and not finalizar:
        pygame.time.wait(500) 
        
        fila, columna = mejor_movimiento()
        
        if fila != -1:
            tablero[fila][columna] = 'O'
            
            nueva_profundidad = len(ruta_jugada_real) + 1
            indice_jugada = obtener_indice_jugada([f[:] for f in tablero], nueva_profundidad)
            
            if indice_jugada != -1:
                ruta_jugada_real.append(indice_jugada)

                # GENERAR DINÁMICAMENTE la siguiente capa (opciones de Max)
                generar_siguiente_capa([f[:] for f in tablero], 'X', nueva_profundidad, indice_jugada)
            
            if finalizar_juego() or tablero_lleno():
                finalizar = True
            else:
                turno = 'X'

    # 3. Dibujar y actualizar
    mostrar_tablero()
    dibujar_arbol_niveles()
    
    pygame.display.update()

pygame.quit()