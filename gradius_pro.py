import pygame
import sys
import random
import os

# 1. INICIALIZAR EL MOTOR DE VIDEOJUEGOS
pygame.init()

# Dimensiones de la pantalla
ANCHO = 800
ALTO = 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Gradius Pro - Sistema Game Over")

reloj = pygame.time.Clock()

# TRUCO PARA VENTANA AL FRENTE
try:
    import ctypes
    ctypes.windll.user32.SetForegroundWindow(pygame.display.get_wm_info()['window'])
except:
    pass

# =============================================================
# --- CARGAR RECURSOS (Nave, Meteoritos y Fondo) ---
# =============================================================
carpeta_actual = os.path.dirname(__file__)

# --- Cargar Sprite de la Nave ---
ruta_nave = os.path.join(carpeta_actual, "nave.png")
try:
    sprite_original = pygame.image.load(ruta_nave).convert_alpha()
    ancho_deseado = 60
    proporcion = ancho_deseado / sprite_original.get_width()
    alto_proporcional = int(sprite_original.get_height() * proporcion)
    sprite_nave = pygame.transform.scale(sprite_original, (ancho_deseado, alto_proporcional))
except pygame.error:
    print("No se encontró 'nave.png'. Usando respaldo blanco.")
    sprite_nave = pygame.Surface((60, 30))
    sprite_nave.fill((255, 255, 255))

nave_ancho = sprite_nave.get_width()
nave_alto = sprite_nave.get_height()


# --- Cargar Sprite del Meteorito ---
ruta_meteorito = os.path.join(carpeta_actual, "meteorito.png")
try:
    sprite_met_base = pygame.image.load(ruta_meteorito).convert_alpha()
    uso_meteorito_real = True
except pygame.error:
    print("No se encontró 'meteorito.png'. Se usarán figuras geométricas.")
    uso_meteorito_real = False


# --- Cargar Imagen de Fondo ---
ruta_fondo = os.path.join(carpeta_actual, "fondo.png")
try:
    imagen_fondo = pygame.image.load(ruta_fondo).convert()
    imagen_fondo = pygame.transform.scale(imagen_fondo, (ANCHO, ALTO))
    uso_fondo_real = True
except pygame.error:
    print("No se encontró 'fondo.png'. Se usará el color negro por defecto.")
    uso_fondo_real = False
# =============================================================

# 2. CONFIGURACIÓN DEL JUGADOR
nave_x = 100
nave_y = 300
velocidad_nave = 7

# Listas dinámicas para disparos y enemigos
laseres = []
enemigos = []

# Variables de puntuación y estado de juego
score = 0
meteoritos_destruidos = 0
high_score = 50000
juego_terminado = False # <--- Variable nueva para controlar el fin del juego

# Paleta de colores Retro (RGB)
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
ROJO_GAME_OVER = (230, 20, 20)
AZUL_HUD = (0, 0, 180)
CIAN_LASER = (0, 240, 245)
MARRON_NES = (168, 68, 0)

# Fuentes para los textos
fuente = pygame.font.SysFont("Courier", 24, bold=True)
fuente_gigante = pygame.font.SysFont("Courier", 65, bold=True) # Para el "GAME OVER"

# 3. BUCLE PRINCIPAL
while True:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
            
        # Detectar teclas cuando estás en la pantalla de Game Over
        if juego_terminado and evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_r: # Presiona R para reiniciar por completo
                juego_terminado = False
                score = 0
                meteoritos_destruidos = 0
                enemigos.clear()
                laseres.clear()
                nave_x = 100
                nave_y = 300
            if evento.key == pygame.K_ESCAPE: # Presiona ESC para cerrar el juego
                pygame.quit()
                sys.exit()

    # --- LÓGICA SI EL JUEGO SIGUE ACTIVO ---
    if not juego_terminado:
        # CONTROLES DE MOVIMIENTO
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_UP] and nave_y > 60:
            nave_y -= velocidad_nave
        if teclas[pygame.K_DOWN] and nave_y < (500 - nave_alto):
            nave_y += velocidad_nave
        if teclas[pygame.K_LEFT] and nave_x > 20:
            nave_x -= velocidad_nave
        if teclas[pygame.K_RIGHT] and nave_x < 700:
            nave_x += velocidad_nave
            
        # SISTEMA DE DISPAROS
        if teclas[pygame.K_SPACE]:
            if len(laseres) < 5 and (len(laseres) == 0 or laseres[-1][0] < nave_x + 120):
                laseres.append([nave_x + nave_ancho, nave_y + (nave_alto // 2)])

        # Mover láseres
        for laser in laseres[:]:
            laser[0] += 12
            if laser[0] > ANCHO:
                laseres.remove(laser)

        # Generar meteoritos
        if random.randint(1, 30) == 1 and len(enemigos) < 6:
            tamano_aleatorio = random.randint(20, 75)
            velocidad_aleatoria = random.randint(3, 7) if tamano_aleatorio < 45 else random.randint(2, 4)
            enemigos.append([ANCHO, random.randint(70, 420), tamano_aleatorio, velocidad_aleatoria])

        # Controlar meteoritos y colisiones
        for enemigo in enemigos[:]:
            enemigo[0] -= enemigo[3] 
            if enemigo[0] < -80:
                enemigos.remove(enemigo)
                continue
                
            tam = enemigo[2]
            
            # COLISIÓN 1: Láser golpea Meteorito
            for laser in laseres[:]:
                if enemigo[0] < laser[0] < enemigo[0] + tam and enemigo[1] < laser[1] < enemigo[1] + tam:
                    score += 100
                    meteoritos_destruidos += 1
                    if laser in laseres: laseres.remove(laser)
                    if enemigo in enemigos: enemigos.remove(enemigo)
                    break
            
            # COLISIÓN 2: Meteorito golpea a la NAVE
            if (nave_x < enemigo[0] + tam and nave_x + nave_ancho > enemigo[0] and
                nave_y < enemigo[1] + tam and nave_y + nave_alto > enemigo[1]):
                
                # ¡Activamos el Game Over!
                juego_terminado = True
                break

    # 5. RENDERIZADO
    if uso_fondo_real:
        pantalla.blit(imagen_fondo, (0, 0))
    else:
        pantalla.fill(NEGRO)

    # Dibujar Escenario Montañoso
    pygame.draw.polygon(pantalla, MARRON_NES, [(0,0), (200,40), (400,60), (600,30), (ANCHO,0), (ANCHO, 50), (0, 50)])
    pygame.draw.polygon(pantalla, MARRON_NES, [(0,ALTO-100), (150,ALTO-150), (300,ALTO-110), (500,ALTO-180), (700,ALTO-120), (ANCHO,ALTO-100), (ANCHO,ALTO), (0,ALTO)])

    # Dibujar Láseres
    for laser in laseres:
        pygame.draw.rect(pantalla, CIAN_LASER, (laser[0], laser[1] - 2, 25, 4))

    # Dibujar la Nave (Solo si no ha terminado el juego)
    if not juego_terminado:
        pantalla.blit(sprite_nave, (nave_x, nave_y))

    # Dibujar Meteoritos
    for enemigo in enemigos:
        x_pos = enemigo[0]
        y_pos = enemigo[1]
        tam = enemigo[2]
        if uso_meteorito_real:
            sprite_escalado = pygame.transform.scale(sprite_met_base, (tam, tam))
            pantalla.blit(sprite_escalado, (x_pos, y_pos))
        else:
            radio = tam // 2
            pygame.draw.circle(pantalla, (255, 100, 100), (x_pos + radio, y_pos + radio), radio)

    # Interfaz Inferior (HUD)
    pygame.draw.rect(pantalla, AZUL_HUD, (0, ALTO - 60, ANCHO, 60))
    texto_1p = fuente.render(f"SCORE: {str(score).zfill(6)}", True, BLANCO)
    texto_meteoros = fuente.render(f"METEORS: {str(meteoritos_destruidos).zfill(3)}", True, BLANCO)
    texto_items = fuente.render("[SPEED UP] [MISSILE] [DOUBLE] [LASER] [OPTION]", True, BLANCO)
    
    pantalla.blit(texto_1p, (40, ALTO - 45))
    pantalla.blit(texto_meteoros, (500, ALTO - 45))
    pygame.draw.rect(pantalla, (50, 50, 50), (40, ALTO - 90, 720, 25))
    pantalla.blit(texto_items, (50, ALTO - 88))

    # --- RENDERIZAR PANTALLA OSCURA DE GAME OVER ---
    if juego_terminado:
        # Crea una capa negra semitransparente para oscurecer el fondo del juego
        superficie_oscura = pygame.Surface((ANCHO, ALTO))
        superficie_oscura.fill(NEGRO)
        superficie_oscura.set_alpha(200) # Nivel de opacidad
        pantalla.blit(superficie_oscura, (0, 0))
        
        # Textos de Game Over
        texto_game_over = fuente_gigante.render("GAME OVER", True, ROJO_GAME_OVER)
        texto_reiniciar = fuente.render("Presiona [R] para reiniciar", True, BLANCO)
        texto_salir = fuente.render("Presiona [ESC] para salir", True, BLANCO)
        
        # Dibujamos los letreros centrados matemáticamente
        pantalla.blit(texto_game_over, (ANCHO // 2 - 170, ALTO // 2 - 80))
        pantalla.blit(texto_reiniciar, (ANCHO // 2 - 200, ALTO // 2 + 20))
        pantalla.blit(texto_salir, (ANCHO // 2 - 180, ALTO // 2 + 60))

    pygame.display.flip()
    reloj.tick(60)