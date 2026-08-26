from AgenteIA.Entorno import Entorno
import pygame
import pyttsx4
import textwrap
from Bote import Bote
from Personaje import Personaje


class Rio(Entorno):
    def __init__(self):
        Entorno.__init__(self)
        # incializar pygame
        pygame.init()
        self.habla = pyttsx4.init()
        # "spanish" no es un id de voz valido en Windows (SAPI5) - hay que
        # buscar entre las voces instaladas cual es la de español y usar
        # su id real. Si no encuentra ninguna, sigue con la voz por defecto.
        for voz in self.habla.getProperty('voices'):
            nombre = voz.name.lower() if voz.name else ""
            if "spanish" in nombre or "español" in nombre or "es-" in voz.id.lower():
                self.habla.setProperty('voice', voz.id)
                break
        self.habla.setProperty('rate', 150)

    def get_percepciones(self, agente, estado=None):
        if estado is not None:
            agente.set_percepciones(list(estado))
        agente.programa()

    def elegir_dificultad(self, ventana, font, fondo_img):
        """
        Pantalla simple de seleccion de dificultad, antes de arrancar el
        juego. No usa imagenes nuevas (serian mas assets que pedir al
        usuario): dibuja 3 botones con pygame.draw.rect + texto.
        Devuelve (nombre, max_pistas) donde max_pistas es None para
        pistas ilimitadas, o un entero con el limite.
        """
        opciones = [
            ("FÁCIL", None, (90, 170, 90)),
            ("MEDIO", 5, (200, 160, 60)),
            ("DIFÍCIL", 2, (190, 70, 70)),
        ]
        font_titulo = pygame.font.SysFont(None, 40)
        botones = []  # (rect, nombre, max_pistas)
        ancho_boton, alto_boton = 260, 90
        espacio = 40
        total = len(opciones) * ancho_boton + (len(opciones) - 1) * espacio
        x0 = (1280 - total) // 2
        y0 = 280
        for i, (nombre, limite, color) in enumerate(opciones):
            rect = pygame.Rect(x0 + i * (ancho_boton + espacio), y0, ancho_boton, alto_boton)
            botones.append((rect, nombre, limite, color))

        clock = pygame.time.Clock()
        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    quit()

            ventana.blit(fondo_img, (0, 0))
            titulo = font_titulo.render("Elige la dificultad", True, (0, 0, 0))
            ventana.blit(titulo, (1280 // 2 - titulo.get_width() // 2, 180))

            cursor = pygame.mouse.get_pos()
            click = pygame.mouse.get_pressed() == (1, 0, 0)

            for rect, nombre, limite, color in botones:
                hover = rect.collidepoint(cursor)
                pygame.draw.rect(ventana, color, rect, border_radius=10)
                if hover:
                    pygame.draw.rect(ventana, (0, 0, 0), rect, width=3, border_radius=10)
                    if click:
                        pygame.display.update()
                        return nombre, limite

                texto_nombre = font.render(nombre, True, (255, 255, 255))
                ventana.blit(texto_nombre, (rect.centerx - texto_nombre.get_width() // 2, rect.y + 20))
                sub = "Pistas ilimitadas" if limite is None else f"{limite} pistas"
                texto_sub = font.render(sub, True, (255, 255, 255))
                ventana.blit(texto_sub, (rect.centerx - texto_sub.get_width() // 2, rect.y + 55))

            pygame.display.update()
            clock.tick(30)

    def ejecutar(self, agente):
        # definimos la ventana principal
        ancho = 1280
        altura = 650
        ventana = pygame.display.set_mode((ancho, altura))
        pygame.display.set_caption('Inteligencia Artificial I')

        negro = (0, 0, 0)

        # cargamos imagenes
        agente_img = pygame.image.load('imagenes/agente.png')
        bote_img = pygame.image.load('imagenes/bote.png')
        fondo_img = pygame.image.load('imagenes/fondo.png')
        pacifico_img = pygame.image.load('imagenes/pacifico.png')
        pacifico1_img = pygame.image.load('imagenes/pacifico1.png')
        verdugo_img = pygame.image.load('imagenes/verdugo.png')
        verdugo1_img = pygame.image.load('imagenes/verdugo1.png')
        nuevo_img = pygame.image.load('imagenes/nuevo.png')
        nuevo1_img = pygame.image.load('imagenes/nuevo1.png')
        agente_btn_img = pygame.image.load('imagenes/agente_btn.png')
        agente_btn1_img = pygame.image.load('imagenes/agente_btn1.png')
        fin_img = pygame.image.load('imagenes/fin.png')
        victoria_img = pygame.image.load('imagenes/victoria.png')
        go_img = pygame.image.load('imagenes/go.png')
        go1_img = pygame.image.load('imagenes/go1.png')
        sonido_on_img = pygame.image.load('imagenes/sonidoon.png')
        sonido_off_img = pygame.image.load('imagenes/sonidooff.png')

        # cargamos sonido
        snd_fin = pygame.mixer.Sound('sonido/sonido_fin.wav')
        snd_victoria = pygame.mixer.Sound('sonido/sonido_ganador.wav')
        snd_exito = pygame.mixer.Sound('sonido/success.wav')
        font = pygame.font.SysFont(None, 25)

        # --- Parte 3 (niveles de dificultad): antes de arrancar el
        # juego, el jugador elige cuantas pistas va a tener disponibles.
        # 'max_pistas' queda en None para ilimitadas (facil), o con un
        # numero entero como tope (medio/dificil).
        _, max_pistas = self.elegir_dificultad(ventana, font, fondo_img)
        pistas_usadas = 0

        x = (ancho * 0.1)
        y = (altura * 0.8)
        x_nuevo, y_nuevo = 0, 0

        # insertamos los personajes en la orilla izquierda y los colocamos en la esena
        personajes = []
        personajes.insert(0, Personaje(x - 135, y - 100, 0, 0, 'P', 'izquierda', pacifico_img, pacifico1_img, ventana))
        personajes.insert(1, Personaje(x - 90, y - 100, 0, 0, 'P', 'izquierda', pacifico_img, pacifico1_img, ventana))
        personajes.insert(2, Personaje(x - 45, y - 100, 0, 0, 'P', 'izquierda', pacifico_img, pacifico1_img, ventana))
        personajes.insert(3, Personaje(x - 135, y - 250, 0, 0, 'V', 'izquierda', verdugo_img, verdugo1_img, ventana))
        personajes.insert(4, Personaje(x - 90, y - 250, 0, 0, 'V', 'izquierda', verdugo_img, verdugo1_img, ventana))
        personajes.insert(5, Personaje(x - 45, y - 250, 0, 0, 'V', 'izquierda', verdugo_img, verdugo1_img, ventana))

        # posibles tripulantes en el bote
        en_bote = []
        en_bote.insert(0, Bote(157, 478, 2, pacifico1_img, verdugo1_img, ventana))
        en_bote.insert(1, Bote(656, 478, 3, pacifico1_img, verdugo1_img, ventana))
        en_bote.insert(2, Bote(318, 478, 4, pacifico1_img, verdugo1_img, ventana))
        en_bote.insert(3, Bote(817, 478, 5, pacifico1_img, verdugo1_img, ventana))

        clock = pygame.time.Clock()
        finalizado = False
        pos_bote = 0
        a, b = 0, 0

        accion = [a, b]  # numero de verdugos y pacificos a mover
        pafi, verdug, bt = 3, 3, 1  # Indica 3 verdugos, 3 pacificos en orilla izquierda
        # Representacion del estado
        estado = [pafi, verdug, bt]  # indica estado en orilla izquierda (numero de pacificos y verdugos)

        fin_juego = False
        fin_jugador, victoria_jugador = False, False
        izquierda, derecha = False, False
        victoria = False
        num_movida = 0

        # cargar sonido de fondo
        pygame.mixer.music.load('sonido/sonido_fondo.mp3')
        pygame.mixer.music.play(-1)
        sonido = True
        con_agente = False
        instruccion_actual = ""
        instruccion_hablada = False
        # --- Parte 3 (pistas graduales): en vez de rastrear un indice
        # 'paso_agente' que avanza solo, guardamos UNA sola instruccion
        # a la vez (la que corresponde al estado actual) y detectamos el
        # "flanco de subida" del click en el boton AGENTE (recien
        # presionado, no "mientras esta presionado") para que cada click
        # pida exactamente una pista nueva.
        clic_agente_anterior = False
        # Guarda a que estado deberia llegar el rio si el jugador sigue
        # la pista actual (es decir, agente.camino[1] en el momento en
        # que se pidio la pista). Cuando el estado real del juego llega
        # ahi, sabemos que el jugador YA aplico la pista, y la ocultamos
        # automaticamente para que no quede pegada en pantalla.
        # Apaga los parpadeos al cumplir la pista
        estado_esperado_tras_pista = None
        for p in personajes:
                    p.sugerido = False

        # --- Parte 3: precalculamos cuantas movidas necesita la solucion
        # optima (BFS), SIN afectar el estado que ve el jugador, para
        # poder calificar despues su desempeño con estrellas. Usamos una
        # instancia aparte para no pisar agente.camino si el jugador luego
        # pide una pista a mitad de partida.
        texto_explicacion = ""
        explicacion_hablada = False
        pasos_optimos = None
        estrellas = 0
        try:
            from AgenteMapu import AgenteMapu
            agente_optimo = AgenteMapu()
            agente_optimo.set_estado_inicial([3, 3, 1])
            agente_optimo.set_estado_meta([0, 0, 0])
            agente_optimo.programa()
            if agente_optimo.camino:
                pasos_optimos = len(agente_optimo.camino) - 1
        except Exception:
            pasos_optimos = None

        while not finalizado:
            # cargar imagenes de inicio
            # imagen de fondo
            ventana.blit(fondo_img, (0, 0))
            # boton para iniciar nuevo juego
            ventana.blit(nuevo_img, (1000, 45))
            # boton para habilitar sonido
            ventana.blit(agente_btn_img, (700, 45))
            # boton para habilitar sonido
            if sonido:
                ventana.blit(sonido_on_img, (1150, 40))
            else:
                ventana.blit(sonido_off_img, (1150, 40))
            # para cada evento del array de eventos capturados de teclado y mouse....
            for evento in pygame.event.get():
                # si apretamos x de la ventana, salimos del juego
                if evento.type == pygame.QUIT:
                    finalizado = True

            # cargar imagenes para los personajes (el vector de personajes)
            for i in range(6):
                personajes[i].mostrar()

            # mostrar estados, acciones, numero de movimientos
            msg_estado = font.render("Estado: " + str(estado), True, negro)
            ventana.blit(msg_estado, [20, 20])

            msg_accion = font.render("Accion: " + str(accion), True, negro)
            ventana.blit(msg_accion, [20, 50])

            msg_movidas = font.render("Movidas: " + str(num_movida), True, negro)
            ventana.blit(msg_movidas, [20, 80])

            # --- Parte 3 (niveles de dificultad): mostramos cuantas
            # pistas le quedan al jugador (o el simbolo de infinito si
            # eligio modo facil).
            texto_pistas = "∞" if max_pistas is None else f"{pistas_usadas}/{max_pistas}"
            msg_pistas = font.render("Pistas: " + texto_pistas, True, negro)
            ventana.blit(msg_pistas, [20, 110])

            # --- Parte 3 (pistas graduales): si el jugador ya llevo el
            # rio al estado que la pista pedia, la pista "se cumplio":
            # la ocultamos automaticamente para que no quede pegada en
            # pantalla mientras el jugador sigue jugando otras cosas.
            if con_agente and estado_esperado_tras_pista is not None \
                    and estado == estado_esperado_tras_pista:
                con_agente = False
                instruccion_actual = ""
                instruccion_hablada = False
                estado_esperado_tras_pista = None

            if con_agente:
                ventana.blit(agente_img, (200, 40))
                if instruccion_actual:
                    msg_agente = font.render(instruccion_actual, True, negro)
                    ventana.blit(msg_agente, [200, 110])

            # capturamos las coordenadas del cursor del mouse
            cursor = pygame.mouse.get_pos()

            # click para habilitar y deshabilitar sonido
            # verificamos si el cursor esta en el area del boton sonido
            if 1150 + 50 > cursor[0] > 1150 and 40 + 50 > cursor[1] > 40:
                # si sonido estaba habilitado
                if sonido:
                    # cambiar a boton deshabilitado
                    ventana.blit(sonido_off_img, (1150, 40))
                else:
                    # caso contrario mostrar boton habilitado
                    ventana.blit(sonido_on_img, (1150, 40))
                # si se detecta click izquierdo del mouse
                if pygame.mouse.get_pressed() == (1, 0, 0):
                    if sonido:
                        # cambiamos la bandera sonido, y colocamos pausa a la musica
                        sonido = False
                        pygame.mixer.music.pause()
                    else:
                        # habilitamos la bandera sonido y colocamos play a la musica
                        sonido = True
                        pygame.mixer.music.play()

            # click para nuevo juego
            # verificamos si el cursor esta en el area del boton nuevo
            if 1000 + 119 > cursor[0] > 1000 and 45 + 36 > cursor[1] > 45:
                ventana.blit(nuevo1_img, (1000, 20))
                # si se hace click en el boton nuevo
                if pygame.mouse.get_pressed() == (1, 0, 0):
                    # reiniciamos el entorno rio y a los agentes
                    self.run()

            # click para pedir una pista al agente
            # verificamos si el cursor esta en el area del boton agente
            if 700 + 119 > cursor[0] > 700 and 45 + 36 > cursor[1] > 45:
                ventana.blit(agente_btn1_img, (700, 20))
                # --- Parte 3 (pistas graduales): detectamos el FLANCO de
                # subida del click (recien presionado en ESTE frame, no
                # "sigue presionado"). Asi, cada click pide exactamente
                # una pista nueva, en vez de disparar la narracion en
                # bucle mientras el boton del mouse siga apretado.
                click_actual = pygame.mouse.get_pressed() == (1, 0, 0)
                if click_actual and not clic_agente_anterior:
                    ventana.blit(agente_img, (200, 40))

                    if estado == [0, 0, 0]:
                        instruccion_actual = "¡Ya llevaste a todos a salvo! No hace falta más ayuda."
                        estado_esperado_tras_pista = None
                    # --- Parte 3 (niveles de dificultad): si ya se
                    # agotaron las pistas de este nivel, avisamos sin
                    # gastar ninguna mas ni volver a llamar al agente.
                    elif max_pistas is not None and pistas_usadas >= max_pistas:
                        instruccion_actual = "Ya usaste todas tus pistas para este nivel. ¡Tú puedes solo!"
                        estado_esperado_tras_pista = None
                    else:
                        # el agente percibe el estado REAL Y ACTUAL del
                        # rio (no el inicial) y recalcula la solucion
                        # desde ahi. Esto hace que la pista sea siempre
                        # correcta, incluso si el jugador se desvio del
                        # camino que el agente habia sugerido antes.
                        self.get_percepciones(agente, estado)
                        if agente.acciones:
                            instruccion_actual = agente.acciones[0]
                            # el segundo estado del camino (camino[0] es
                            # el actual) es a donde debe llegar el rio
                            # si el jugador aplica esta pista
                            dp, dv = agente.obtener_movimiento_sugerido()
                            for p in personajes:
                                p.sugerido = False
                                
                            pacificos_iluminados = 0
                            verdugos_iluminados = 0
                            
                            for p in personajes:
                                # p.pos es 0 o 1 cuando están en tierra. Verificamos si están en la orilla del bote
                                if p.pos == pos_bote:
                                    if p.personaje == 'P' and pacificos_iluminados < dp:
                                        p.sugerido = True
                                        pacificos_iluminados += 1
                                    elif p.personaje == 'V' and verdugos_iluminados < dv:
                                        p.sugerido = True
                                        verdugos_iluminados += 1
                            estado_esperado_tras_pista = (
                                list(agente.camino[1]) if agente.camino and len(agente.camino) > 1 else None
                            )
                            pistas_usadas += 1
                        else:
                            instruccion_actual = "No encontré una solución desde este estado."
                            estado_esperado_tras_pista = None

                    instruccion_hablada = False
                    con_agente = True
                clic_agente_anterior = click_actual
            else:
                # si el cursor no esta sobre el boton, igual actualizamos
                # el flanco por si el jugador solto el click fuera del
                # boton (evita que quede "atascado" en True)
                clic_agente_anterior = pygame.mouse.get_pressed() == (1, 0, 0)

            # mostrar bote
            ventana.blit(bote_img, (int(x), int(y)))

            # verificar fin del juego
            if (estado[1] > estado[0] > 0) or (estado[1] < estado[0] < 3):
                ventana.blit(fin_img, (400, 250))
                fin_juego = True

                # --- Parte 3: el agente explica CUAL orilla quedo
                # desprotegida. Como el estado queda "congelado" en cuanto
                # fin_juego es True (el juego ya no permite mas jugadas),
                # calculamos el texto una sola vez y lo guardamos para
                # poder mostrarlo como subtitulo en cada frame.
                if not texto_explicacion:
                    try:
                        texto_explicacion = agente.explicar_invalidez(estado) or ""
                    except Exception:
                        texto_explicacion = ""

                # --- Subtitulo en pantalla (accesibilidad)
                if texto_explicacion:
                    y_sub = 470
                    for linea in textwrap.wrap(texto_explicacion, width=68):
                        ventana.blit(font.render(linea, True, negro), [130, y_sub])
                        y_sub += 24

                if texto_explicacion and not explicacion_hablada:
                    explicacion_hablada = True
                    pygame.display.update()
                    if sonido:
                        print(texto_explicacion)
                        self.habla.say(texto_explicacion)
                        self.habla.runAndWait()

            # verificar victoria
            if estado == [0, 0, 0] and accion == [0, 0]:
                if not victoria and pasos_optimos:
                    # --- Parte 3: calificamos al jugador comparando sus
                    # movidas contra el optimo que calcula el propio
                    # agente (BFS). 3 estrellas = igualo o mejoro el
                    # optimo (por si el agente no encuentra el minimo
                    # absoluto), 2 = se acerco bastante, 1 = lo logro
                    # igual, que ya es un mérito para un jugador chico.
                    if num_movida <= pasos_optimos:
                        estrellas = 3
                    elif num_movida <= pasos_optimos + 2:
                        estrellas = 2
                    else:
                        estrellas = 1
                ventana.blit(victoria_img, (400, 250))
                victoria = True

            # --- Parte 3: mostramos el puntaje mientras dure la pantalla
            # de victoria \
            if victoria and pasos_optimos:
                texto_estrellas = "*" * estrellas + "-" * (3 - estrellas)
                msg_estrellas = font.render(
                    f"{texto_estrellas}  ({num_movida} movidas, óptimo: {pasos_optimos})",
                    True, negro)
                ventana.blit(msg_estrellas, [400, 210])

            if not fin_juego and not victoria:
                # verificar boton "GO"
                if 590 + 88 > cursor[0] > 590 and 300 + 90 > cursor[1] > 300 and accion != [0, 0]:
                    ventana.blit(go1_img, (590, 300))
                    # si se hace click izquierdo en el boton go.....
                    if pygame.mouse.get_pressed() == (1, 0, 0):
                        # si el bote esta en orilla izquierda
                        if pos_bote == 0:
                            x_nuevo = 10
                            for i in range(6):
                                if personajes[i].pos == 2 or personajes[i].pos == 4:
                                    personajes[i].x_mas = 10
                        # si el bote esta en orilla derecha
                        else:
                            x_nuevo = -10
                            for i in range(6):
                                if personajes[i].pos == 3 or personajes[i].pos == 5:
                                    personajes[i].x_mas = -10
                # si no le damos click solo mostramos el boton
                else:
                    ventana.blit(go_img, (590, 300))

                # detener el movimiento del bote
                if x >= 620 and pos_bote == 0:
                    x_nuevo = 0
                    for i in range(6):
                        personajes[i].x_mas = 0
                    pos_bote = 1
                    num_movida += 1
                    estado[0], estado[1], estado[2] = estado[0] - accion[0], estado[1] - accion[1], 0
                    for i in range(6):
                        if personajes[i].pos == 2:
                            personajes[i].pos = 3
                            personajes[i].izq_der = 'derecha'
                            personajes[i].rect_x += 900
                        if personajes[i].pos == 4:
                            personajes[i].pos = 5
                            personajes[i].izq_der = 'derecha'
                            personajes[i].rect_x += 900

                if x <= 128 and pos_bote == 1:
                    x_nuevo = 0
                    for i in range(6):
                        personajes[i].x_mas = 0
                    pos_bote = 0
                    num_movida += 1
                    estado[0], estado[1], estado[2] = estado[0] + accion[0], estado[1] + accion[1], 1
                    for i in range(6):
                        if personajes[i].pos == 3:
                            personajes[i].pos = 2
                            personajes[i].rect_x -= 900
                            personajes[i].izq_der = 'izquierda'
                        if personajes[i].pos == 5:
                            personajes[i].pos = 4
                            personajes[i].izq_der = 'izquierda'
                            personajes[i].rect_x -= 900

                # verificar si bote esta lleno
                if accion != [1, 1] and accion != [0, 2] and accion != [2, 0]:
                    for i in range(6):
                        # click para bajar personaje del bote
                        if personajes[i].rect_x + personajes[i].ancho > cursor[0] > personajes[i].rect_x \
                                and personajes[i].rect_y + personajes[i].altura > cursor[1] > personajes[i].rect_y:
                            if personajes[i].pos == 0 and personajes[i].izq_der == 'izquierda' \
                                    and pos_bote == 0:
                                personajes[i].mover()
                                if pygame.mouse.get_pressed() == (1, 0, 0):
                                    if personajes[i].sugerido:
                                        snd_exito.play()
                                    personajes[i].sugerido = False
                                    if personajes[i].personaje == 'P':
                                        a += 1
                                    elif personajes[i].personaje == 'V':
                                        b += 1
                                    if accion == [0, 1] or accion == [1, 0]:
                                        for k in range(6):
                                            if personajes[k].pos == 2:
                                                izquierda = True
                                            if personajes[k].pos == 4:
                                                derecha = True
                                        if izquierda:
                                            personajes[i].x, personajes[i].y = x + 180, y - 50
                                            personajes[i].pos = 4
                                        elif derecha:
                                            personajes[i].x, personajes[i].y = x + 20, y - 50
                                            personajes[i].pos = 2
                                    else:
                                        personajes[i].x, personajes[i].y = x + 20, y - 50
                                        personajes[i].pos = 2

                            elif personajes[i].pos == 1 and personajes[i].izq_der == 'derecha' and pos_bote == 1:
                                personajes[i].mover()
                                if pygame.mouse.get_pressed() == (1, 0, 0):
                                    if personajes[i].sugerido:
                                        snd_exito.play()
                                    personajes[i].sugerido = False
                                    if personajes[i].personaje == 'P':
                                        a += 1
                                    elif personajes[i].personaje == 'V':
                                        b += 1
                                    if accion == [0, 1] or accion == [1, 0]:
                                        for k in range(6):
                                            if personajes[k].pos == 3:
                                                izquierda = True
                                            if personajes[k].pos == 5:
                                                derecha = True
                                        if izquierda:
                                            personajes[i].x, personajes[i].y = x + 180, y - 50
                                            personajes[i].pos = 5
                                        elif derecha:
                                            personajes[i].x, personajes[i].y = x + 20, y - 50
                                            personajes[i].pos = 3
                                    else:
                                        personajes[i].x, personajes[i].y = x + 20, y - 50
                                        personajes[i].pos = 3

                # verificar si hay uno o dos personajes en el bote
                if accion != [0, 0]:
                    for j in range(4):
                        if en_bote[j].x + en_bote[j].ancho > cursor[0] > en_bote[j].x and \
                                en_bote[j].y + en_bote[j].altura > cursor[1] > en_bote[j].y:
                            k = 7
                            for i in range(6):
                                if personajes[i].pos == en_bote[j].pos:
                                    k = i
                            if k != 7:
                                en_bote[j].mover(x, y, personajes[k].personaje)
                                if pygame.mouse.get_pressed() == (1, 0, 0):
                                    if personajes[k].personaje == 'P':
                                        a -= 1
                                    elif personajes[k].personaje == 'V':
                                        b -= 1
                                    if personajes[k].izq_der == 'izquierda':
                                        personajes[k].x, personajes[k].y = personajes[k].rect_x - 12, personajes[
                                            k].rect_y
                                        personajes[k].pos = 0
                                    elif personajes[k].izq_der == 'derecha':
                                        personajes[k].x, personajes[k].y = personajes[k].rect_x - 12, personajes[
                                            k].rect_y
                                        personajes[k].pos = 1
                                    if en_bote[j].pos == 2 or en_bote[j].pos == 3:
                                        izquierda = False
                                    elif en_bote[j].pos == 4 or en_bote[j].pos == 5:
                                        derecha = False

                # actualizar la posición del barco para el movimiento
                x = x + x_nuevo

                # actualizar la posicion de los personajes para el movimiento
                for i in range(6):
                    personajes[i].x += personajes[i].x_mas
                accion = [a, b]

            # acciones para fin del juego
            elif fin_juego and not fin_jugador:
                pygame.mixer.music.stop()
                snd_fin.play(0)
                fin_jugador = True

            # acciones para victoria
            elif victoria and not victoria_jugador:
                pygame.mixer.music.stop()
                snd_victoria.play(0)
                victoria_jugador = True

            pygame.display.update()
            clock.tick(25)
            # --- Parte 3 (pistas graduales): 'instruccion_actual' guarda
            # UNA sola pista (la que corresponde al ultimo click en
            # AGENTE). Se habla una unica vez por pista; para escuchar el
            # siguiente paso el jugador debe volver a presionar el boton,
            # que recalculara la pista desde el estado real en ese
            # momento (ver el handler del click, mas arriba).
            if con_agente and instruccion_actual and not instruccion_hablada:
                print(instruccion_actual)
                if sonido:
                    self.habla.say(instruccion_actual)
                    self.habla.runAndWait()
                instruccion_hablada = True

        pygame.quit()
        quit()