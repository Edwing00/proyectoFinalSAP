import numpy as np #se usa Numpy para el tablero 
import random # para decidir quien empieza y movimientos aleatorios
import pygame # biblioteca para crear la interfaz del juego
import sys # añadir funciones de python
import math # convertir posicion del mause a una columna
import os # buscar archivos de sonido

# -----------------------------
# ASIGNACION DE COLORES
# -----------------------------
AZUL = (0, 0, 255)
NEGRO = (0, 0, 0)
ROJO = (255, 0, 0)
AMARILLO = (255, 255, 0)
BLANCO = (255, 255, 255)
VERDE = (0, 255, 0)
GRIS = (120, 120, 120)

# -----------------------------
# CONFIGURACIÓN TABLERO
# -----------------------------
# TAMAÑO DE TABLERO
FILAS = 6
COLUMNAS = 7
# IDENTIFICAR TURNO
JUGADOR = 0
IA = 1
# VALORES EN EL TABLERO
VACIO = 0
FICHA_JUGADOR = 1
FICHA_IA = 2
VENTANA_GANADORA = 4

# -----------------------------
# FUNCIONES DEL TABLERO
# -----------------------------
def crear_tablero():
    return np.zeros((FILAS, COLUMNAS))

def colocar_ficha(tablero, fila, columna, ficha):
    tablero[fila][columna] = ficha

def es_ubicacion_valida(tablero, columna):
    return 0 <= columna < COLUMNAS and tablero[FILAS - 1][columna] == 0

def siguiente_fila_abierta(tablero, columna):
    for r in range(FILAS):
        if tablero[r][columna] == 0:
            return r
    return None

def movimiento_ganador(tablero, ficha):
    # Horizontales
    for c in range(COLUMNAS - 3):
        for r in range(FILAS):
            if all([tablero[r][c + i] == ficha for i in range(VENTANA_GANADORA)]):
                return True
    # Verticales
    for c in range(COLUMNAS):
        for r in range(FILAS - 3):
            if all([tablero[r + i][c] == ficha for i in range(VENTANA_GANADORA)]):
                return True
    # Diagonal positiva
    for c in range(COLUMNAS - 3):
        for r in range(FILAS - 3):
            if all([tablero[r + i][c + i] == ficha for i in range(VENTANA_GANADORA)]):
                return True
    # Diagonal negativa
    for c in range(COLUMNAS - 3):
        for r in range(3, FILAS):
            if all([tablero[r - i][c + i] == ficha for i in range(VENTANA_GANADORA)]):
                return True
    return False

def obtener_ubicaciones_validas(tablero):
    return [c for c in range(COLUMNAS) if es_ubicacion_valida(tablero, c)]

def es_empate(tablero):
    return len(obtener_ubicaciones_validas(tablero)) == 0

# -----------------------------
# IA: EVALUACIÓN
# -----------------------------
def evaluar_ventana(ventana, ficha): #ASIGNA VALOR DE "AMENAZA"segun la ficha
    puntaje = 0
    ficha_oponente = FICHA_JUGADOR if ficha == FICHA_IA else FICHA_IA

    if ventana.count(ficha) == 4:
        puntaje += 100
    elif ventana.count(ficha) == 3 and ventana.count(VACIO) == 1:
        puntaje += 5
    elif ventana.count(ficha) == 2 and ventana.count(VACIO) == 2:
        puntaje += 2
    if ventana.count(ficha_oponente) == 3 and ventana.count(VACIO) == 1:
        puntaje -= 4
    return puntaje

def puntaje_tablero(tablero, ficha):
    puntaje = 0
    columna_central = [int(i) for i in list(tablero[:, COLUMNAS // 2])]
    puntaje += columna_central.count(ficha) * 3

    # Horizontales
    for r in range(FILAS):
        fila_array = [int(i) for i in list(tablero[r, :])]
        for c in range(COLUMNAS - 3):
            ventana = fila_array[c:c + VENTANA_GANADORA]
            puntaje += evaluar_ventana(ventana, ficha)

    # Verticales
    for c in range(COLUMNAS):
        columna_array = [int(i) for i in list(tablero[:, c])]
        for r in range(FILAS - 3):
            ventana = columna_array[r:r + VENTANA_GANADORA]
            puntaje += evaluar_ventana(ventana, ficha)

    # Diagonales
    for r in range(FILAS - 3):
        for c in range(COLUMNAS - 3):
            ventana = [tablero[r + i][c + i] for i in range(VENTANA_GANADORA)]
            puntaje += evaluar_ventana(ventana, ficha)
    for r in range(FILAS - 3):
        for c in range(COLUMNAS - 3):
            ventana = [tablero[r + 3 - i][c + i] for i in range(VENTANA_GANADORA)]
            puntaje += evaluar_ventana(ventana, ficha)
    return puntaje

def es_nodo_terminal(tablero):
    return movimiento_ganador(tablero, FICHA_JUGADOR) or movimiento_ganador(tablero, FICHA_IA) or es_empate(tablero)

def minimax(tablero, profundidad, alfa, beta, maximizando):
    ubicaciones_validas = obtener_ubicaciones_validas(tablero)
    es_terminal = es_nodo_terminal(tablero)

    if profundidad == 0 or es_terminal:
        if es_terminal:
            if movimiento_ganador(tablero, FICHA_IA):
                return (None, 10**12)
            elif movimiento_ganador(tablero, FICHA_JUGADOR):
                return (None, -10**12)
            else:
                return (None, 0)
        else:
            return (None, puntaje_tablero(tablero, FICHA_IA))

    if maximizando:
        valor = -math.inf
        columna = random.choice(ubicaciones_validas)
        for col in ubicaciones_validas:
            fila = siguiente_fila_abierta(tablero, col)
            if fila is None:
                continue
            tablero_copia = tablero.copy()
            colocar_ficha(tablero_copia, fila, col, FICHA_IA)
            nuevo_valor = minimax(tablero_copia, profundidad - 1, alfa, beta, False)[1]
            if nuevo_valor > valor:
                valor = nuevo_valor
                columna = col
            alfa = max(alfa, valor)
            if alfa >= beta:
                break
        return columna, valor
    else:
        valor = math.inf
        columna = random.choice(ubicaciones_validas)
        for col in ubicaciones_validas:
            fila = siguiente_fila_abierta(tablero, col)
            if fila is None:
                continue
            tablero_copia = tablero.copy()
            colocar_ficha(tablero_copia, fila, col, FICHA_JUGADOR)
            nuevo_valor = minimax(tablero_copia, profundidad - 1, alfa, beta, True)[1]
            if nuevo_valor < valor:
                valor = nuevo_valor
                columna = col
            beta = min(beta, valor)
            if alfa >= beta:
                break
        return columna, valor

# -----------------------------
# INTERFAZ GRÁFICA
# -----------------------------
def dibujar_tablero(tablero):
    for c in range(COLUMNAS):
        for r in range(FILAS):
            pygame.draw.rect(pantalla, AZUL, (c * TAMCUADRO, r * TAMCUADRO + TAMCUADRO, TAMCUADRO, TAMCUADRO))
            pygame.draw.circle(pantalla, NEGRO, (int(c * TAMCUADRO + TAMCUADRO / 2),
                                                 int(r * TAMCUADRO + TAMCUADRO + TAMCUADRO / 2)), RADIO)

    for c in range(COLUMNAS):
        for r in range(FILAS):
            if tablero[r][c] == FICHA_JUGADOR:
                pygame.draw.circle(pantalla, ROJO, (int(c * TAMCUADRO + TAMCUADRO / 2),
                                                    altura - int(r * TAMCUADRO + TAMCUADRO / 2)), RADIO)
            elif tablero[r][c] == FICHA_IA:
                pygame.draw.circle(pantalla, AMARILLO, (int(c * TAMCUADRO + TAMCUADRO / 2),
                                                        altura - int(r * TAMCUADRO + TAMCUADRO / 2)), RADIO)
    pygame.display.update()

# -----------------------------
# CONFIGURACIÓN DE SONIDO
# -----------------------------
pygame.init()
pygame.mixer.init()

carpeta_base = os.path.dirname(os.path.abspath(__file__))
carpeta_sonidos = carpeta_base

def cargar_sonido(nombre_archivo, tipo="fx"):
    ruta = os.path.join(carpeta_sonidos, nombre_archivo)
    if not os.path.exists(ruta):
        print(f"No se encontró el archivo de sonido: {nombre_archivo}")
        return None
    try:
        if tipo == "musica":
            pygame.mixer.music.load(ruta)
            return True
        else:
            return pygame.mixer.Sound(ruta)
    except Exception as e:
        print(f"Error cargando sonido {nombre_archivo}: {e}")
        return None

musica_cargada = False
if cargar_sonido("Original Me.mp3", "musica"):
    musica_cargada = True
    pygame.mixer.music.set_volume(0.4)
    pygame.mixer.music.play(-1)

sonido_ficha = cargar_sonido("Ficha.wav")
sonido_ganar = cargar_sonido("Victoria.wav")

# -----------------------------
# CONFIGURACIÓN JUEGO
# -----------------------------
def reiniciar_juego():
    global tablero, game_over, turno
    tablero = crear_tablero()
    dibujar_tablero(tablero)
    game_over = False
    turno = random.randint(JUGADOR, IA)
    if musica_cargada:
        pygame.mixer.music.play(-1)

tablero = crear_tablero()
game_over = False
turno = random.randint(JUGADOR, IA)
TAMCUADRO = 100
width = COLUMNAS * TAMCUADRO
altura = (FILAS + 1) * TAMCUADRO
size = (width, altura)
RADIO = int(TAMCUADRO / 2 - 5)
pantalla = pygame.display.set_mode(size)
fuente = pygame.font.SysFont("monospace", 75)
fuente_peque = pygame.font.SysFont("monospace", 35)
dibujar_tablero(tablero)
pygame.display.update()

# -----------------------------
# CONTROLADOR DE VOLUMEN 
# -----------------------------
volumen = 0.4  # volumen inicial
fuente_volumen = pygame.font.SysFont("monospace", 24)  

def ajustar_volumen(delta):
    global volumen
    volumen = max(0.0, min(1.0, volumen + delta))
    pygame.mixer.music.set_volume(volumen)
    if sonido_ficha:
        sonido_ficha.set_volume(volumen)
    if sonido_ganar:
        sonido_ganar.set_volume(volumen)

def mostrar_control_volumen():
    ancho_barra = 160
    alto_barra = 10
    margen = 20
    espacio_superior = 20

    x = width - ancho_barra - margen
    y = espacio_superior

    pygame.draw.rect(pantalla, GRIS, (x, y, ancho_barra, alto_barra), border_radius=5)
    pygame.draw.rect(pantalla, VERDE, (x, y, int(ancho_barra * volumen), alto_barra), border_radius=5)

    texto = fuente_volumen.render(f"{int(volumen * 100)}%", True, BLANCO)
    texto_rect = texto.get_rect(midtop=(x + ancho_barra / 2, y - 22))
    pantalla.blit(texto, texto_rect)

# -----------------------------
# BUCLE PRINCIPAL
# -----------------------------
while True:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_r and game_over:
                reiniciar_juego()
            if evento.key == pygame.K_UP:
                ajustar_volumen(0.1)
            if evento.key == pygame.K_DOWN:
                ajustar_volumen(-0.1)

        if evento.type == pygame.MOUSEMOTION:
            pygame.draw.rect(pantalla, NEGRO, (0, 0, width, TAMCUADRO))
            posx = evento.pos[0]
            if turno == JUGADOR and not game_over:
                pygame.draw.circle(pantalla, ROJO, (posx, int(TAMCUADRO / 2)), RADIO)
            mostrar_control_volumen()
            pygame.display.update()

        if evento.type == pygame.MOUSEBUTTONDOWN and not game_over:
            posx = evento.pos[0]
            col = int(math.floor(posx / TAMCUADRO))
            if not es_ubicacion_valida(tablero, col):
                continue
            fila = siguiente_fila_abierta(tablero, col)
            colocar_ficha(tablero, fila, col, FICHA_JUGADOR)
            if sonido_ficha: sonido_ficha.play()

            if movimiento_ganador(tablero, FICHA_JUGADOR):
                etiqueta = fuente.render("GANASTE", True, ROJO)
                pantalla.blit(etiqueta, (40, 10))
                if sonido_ganar: sonido_ganar.play()
                game_over = True
            elif es_empate(tablero):
                etiqueta = fuente.render("EMPATE", True, BLANCO)
                pantalla.blit(etiqueta, (40, 10))
                game_over = True
            else:
                turno = IA
            dibujar_tablero(tablero)

    if turno == IA and not game_over:
        col, puntaje = minimax(tablero, 5, -math.inf, math.inf, True)
        if col is not None and es_ubicacion_valida(tablero, col):
            fila = siguiente_fila_abierta(tablero, col)
            colocar_ficha(tablero, fila, col, FICHA_IA)
            if sonido_ficha: sonido_ficha.play()

            if movimiento_ganador(tablero, FICHA_IA):
                etiqueta = fuente.render("La IA ganó", True, AMARILLO)
                pantalla.blit(etiqueta, (40, 10))
                if sonido_ganar: sonido_ganar.play()
                game_over = True
            elif es_empate(tablero):
                etiqueta = fuente.render("EMPATE", True, BLANCO)
                pantalla.blit(etiqueta, (40, 10))
                game_over = True

            dibujar_tablero(tablero)
            turno = JUGADOR

    # Mostrar control de volumen
    mostrar_control_volumen()

    # -----------------------------
    # Mensaje reinicio / salida al terminar
    # -----------------------------
    if game_over:
        texto_reinicio = fuente_peque.render("R para reiniciar o ESC para salir", True, BLANCO)
        pantalla.blit(texto_reinicio, (width//2 - texto_reinicio.get_width()//2, TAMCUADRO + 10))

    # Manejo de salida con ESC
    keys = pygame.key.get_pressed()
    if keys[pygame.K_ESCAPE]:
        pygame.quit()
        sys.exit()

    pygame.display.update()
