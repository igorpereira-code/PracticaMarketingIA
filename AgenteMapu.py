from functools import partial
from AgenteIA.AgenteBuscador import AgenteBuscador


class AgenteMapu(AgenteBuscador):

    MOVIMIENTOS = [(1, 0), (2, 0), (0, 1), (0, 2), (1, 1)] 

    def __init__(self):
        AgenteBuscador.__init__(self)
        self.acciones = []
        self.set_tecnica("amplitud")

        for dp, dv in self.MOVIMIENTOS:
            self.add_funcion(partial(self.mover, dp, dv))

    def pasa_aa(self, e):
        
        p, v, b = e
        if not (0 <= p <= 3 and 0 <= v <= 3):
            return False
        # orilla izquierda
        if v > p > 0:
            return False
        # orilla derecha
        p_der, v_der = 3 - p, 3 - v
        if v_der > p_der > 0:
            return False
        return True

    def mover(self, dp, dv, e):
        p, v, b = e
        if b == 1:  #
            disp_p, disp_v, signo = p, v, -1
        else:       
            disp_p, disp_v, signo = 3 - p, 3 - v, 1

        if dp > disp_p or dv > disp_v:
            return e  

        nuevo = [p + signo * dp, v + signo * dv, 1 - b]
        return nuevo if self.pasa_aa(nuevo) else e

    def obtener_instrucciones(self, camino):
        instrucciones = []
        for actual, siguiente in zip(camino, camino[1:]):
            dp = abs(actual[0] - siguiente[0])
            dv = abs(actual[1] - siguiente[1])
            direccion = "derecha" if actual[2] == 1 else "izquierda"
            verbo = "Lleva" if direccion == "derecha" else "Trae"

            partes = []
            if dp:
                partes.append(f"{dp} pacífico" + ("s" if dp > 1 else ""))
            if dv:
                partes.append(f"{dv} verdugo" + ("s" if dv > 1 else ""))

            instrucciones.append(f"{verbo} {' y '.join(partes)} a la {direccion}")
        return instrucciones

    def programa(self):
        percibido = self.get_percepciones()  
        if percibido is not None:
            self.set_estado_inicial(list(percibido))

        super().programa()
        camino = self.get_acciones()

        if camino and camino[-1] == self.get_estado_meta():
            # guardamos el camino de ESTADOS ademas del texto, para que
            # Rio.py pueda comparar el estado real del juego contra el
            # estado que espera cada instruccion (paso a paso automatico)
            self.camino = camino
            self.acciones = self.obtener_instrucciones(camino)
        else:
            self.camino = []
            self.acciones = ["No se encontró una solución."]