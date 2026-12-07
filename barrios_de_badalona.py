"""Juego de memoria para localizar barrios de Badalona."""

from __future__ import annotations

import random
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final
import pygame

Color = tuple[int, int, int]
Point = tuple[int, int]


@dataclass(frozen=True)
class Configuracion:
    ancho: int = 1200
    alto: int = 1000
    titulo: str = "Adivina el barrio, Álvaro García"
    intentos_maximos: int = 4
    puntos_por_acierto: int = 100
    posiciones: tuple[Point, ...] = (
        (795, 565), (750, 600), (700, 680), (620, 650), (680, 610),
        (850, 550), (630, 725), (450, 550), (520, 630), (575, 630),
        (510, 685), (440, 635), (440, 590), (500, 450), (500, 300),
        (625, 300), (615, 525), (715, 475), (720, 350), (600, 450),
        (775, 500), (660, 500), (460, 730), (360, 800), (415, 730),
        (415, 800), (550, 800), (600, 850), (500, 785), (545, 725),
        (600, 690), (410, 840), (500, 860), (450, 830),
    )


class DatosBarrios:
    """Catálogo de barrios agrupado por distrito."""

    DISTRITOS: Final[tuple[tuple[str, ...], ...]] = (
        ("Canyadó", "Casagemes", "Centre", "Coll i Pujol", "Dalt de la Vila", "El Manresà", "El Progrés"),
        ("Montigalà Occidental", "Nova Lloreda", "Sant Crist de Can Cabanyes", "Sistrells", "La Pau", "Puigfred"),
        ("Montigalà Oriental", "Canyet", "Mas Ram", "Bufalà", "Pomar", "Pomar de Dalt", "Bonavista", "Les Guixeres", "Morera"),
        ("La Salut", "Sant Antoni de Llefià", "Sant Joan de Llefià", "Sant Mori de Llefià"),
        ("Gorg", "La Mora", "Congrés", "Can Claris", "El Raval"),
        ("Artigues", "El Remei", "Sant Roc"),
    )

    @classmethod
    def todos(cls) -> tuple[str, ...]:
        return tuple(barrio for distrito in cls.DISTRITOS for barrio in distrito)


class GestorRecursos:
    """Carga y expone las imágenes y sonidos de Multimedia."""

    def __init__(self, base: Path) -> None:
        self.directorio = base / "Multimedia"
        if not self.directorio.is_dir():
            raise FileNotFoundError(f"No existe el directorio de recursos: {self.directorio}")
        self.imagenes = self._cargar_archivos((".jpg", ".png"))
        self.sonidos = self._cargar_archivos((".mp3", ".wav", ".ogg"))

    def _cargar_archivos(self, extensiones: tuple[str, ...]) -> dict[str, Path]:
        return {
            archivo.name: archivo
            for archivo in self.directorio.iterdir()
            if archivo.is_file() and archivo.suffix.lower() in extensiones
        }

    def imagen(self, nombre: str) -> pygame.Surface:
        return pygame.image.load(self.imagenes[nombre]).convert_alpha()

    def sonido(self, nombre: str) -> pygame.mixer.Sound:
        return pygame.mixer.Sound(self.sonidos[nombre])


@dataclass
class EstadoPartida:
    """Estado mutable de una partida, aislado de la interfaz gráfica."""

    barrios_pendientes: list[str]
    total_rondas: int
    puntuacion: int = 0
    ronda: int = 0
    intentos: int = 0
    barrio_objetivo: str | None = None

    @classmethod
    def nueva(cls, barrios: tuple[str, ...]) -> "EstadoPartida":
        partida = cls(list(barrios), len(barrios))
        partida.siguiente_barrio()
        return partida

    @property
    def terminada(self) -> bool:
        return self.ronda >= self.total_rondas

    def siguiente_barrio(self) -> None:
        if self.barrios_pendientes:
            self.barrio_objetivo = random.choice(self.barrios_pendientes)
            self.barrios_pendientes.remove(self.barrio_objetivo)

    def registrar_acierto(self, puntos_base: int) -> int:
        puntos = puntos_base if self.intentos == 0 else puntos_base // (self.intentos + 1)
        self.puntuacion += puntos
        self._terminar_ronda()
        return puntos

    def registrar_fallo(self) -> None:
        self.intentos += 1

    def revelar_respuesta(self) -> None:
        self._terminar_ronda()

    def _terminar_ronda(self) -> None:
        self.ronda += 1
        self.intentos = 0
        self.siguiente_barrio()


@dataclass
class BotonBarrio:
    """Control visual y estado de interacción de un barrio."""

    nombre: str
    numero: int
    posicion: Point
    color: Color = (0, 0, 255)
    activo: bool = True
    _circulo: pygame.Rect | None = field(default=None, init=False, repr=False)
    _color_temporal: Color | None = field(default=None, init=False, repr=False)
    _parpadea_hasta: int = field(default=0, init=False, repr=False)

    def dibujar(self, pantalla: pygame.Surface, fuente: pygame.font.Font, ahora: int) -> None:
        if ahora >= self._parpadea_hasta:
            self._color_temporal = None
        color = self._color_temporal or self.color
        self._circulo = pygame.draw.circle(pantalla, color, self.posicion, 12)
        texto = fuente.render(str(self.numero), True, (255, 255, 255))
        pantalla.blit(texto, texto.get_rect(center=self._circulo.center))

    def contiene(self, posicion: Point) -> bool:
        return self.activo and self._circulo is not None and self._circulo.collidepoint(posicion)

    def parpadear(self, color: Color, ahora: int, duracion_ms: int = 250) -> None:
        self._color_temporal = color
        self._parpadea_hasta = ahora + duracion_ms


class InterfazJuego:
    """Renderiza las pantallas sin modificar las reglas de la partida."""

    NEGRO: Final[Color] = (0, 0, 0)

    def __init__(self, pantalla: pygame.Surface, recursos: GestorRecursos, config: Configuracion) -> None:
        self.pantalla = pantalla
        self.fuente = pygame.font.Font(None, 30)
        self.fondo = pygame.transform.scale(recursos.imagen("mapa_modificado.png"), (600, 800))
        self.copas = {
            "oro": recursos.imagen("copa_oro.png"),
            "plata": recursos.imagen("copa_plata.png"),
            "bronce": recursos.imagen("copa_bornce.png"),
        }
        self.sonidos = {
            "acierto": recursos.sonido("Acierto.mp3"),
            "fallo": recursos.sonido("Error.mp3"),
        }

    def dibujar_partida(self, estado: EstadoPartida, botones: tuple[BotonBarrio, ...]) -> None:
        self.pantalla.fill("white")
        self.pantalla.blit(self.fondo, (300, 125))
        self._texto("Bienvenido a Adivina el barrio del municipio de Badalona.", (50, 100))
        self._marcador("Puntuación", estado.puntuacion, (100, 25), (0, 100, 255), (200, 50))
        self._marcador("Ronda", f"{estado.ronda}/{estado.total_rondas}", (900, 25), (0, 255, 0), (200, 50))
        self._marcador("¿Dónde está?", estado.barrio_objetivo or "", (500, 25), (150, 150, 0), (400, 50))
        ahora = pygame.time.get_ticks()
        for boton in botones:
            boton.dibujar(self.pantalla, self.fuente, ahora)

    def dibujar_final(self, estado: EstadoPartida) -> pygame.Rect:
        self.pantalla.fill("yellow")
        copa = self._clasificar_copa(estado)
        self.pantalla.blit(self.copas[copa], (450, 100))
        self._texto(f"Tu puntuación ha sido de {estado.puntuacion}. Has ganado la copa de {copa}. ¡Felicidades!", (200, 650))
        self._texto("Hecho por Álvaro García. Gracias por jugar.", (100, 950), (0, 180, 0))
        boton = pygame.draw.rect(self.pantalla, (0, 0, 255), (500, 800, 200, 50))
        texto = self.fuente.render("Salir", True, (255, 255, 255))
        self.pantalla.blit(texto, texto.get_rect(center=boton.center))
        return boton

    def reproducir(self, nombre: str) -> None:
        self.sonidos[nombre].play()

    def _marcador(self, titulo: str, valor: object, posicion: Point, color: Color, tamano: Point) -> None:
        rect = pygame.draw.rect(self.pantalla, color, (*posicion, *tamano))
        texto = self.fuente.render(f"{titulo}: {valor}", True, self.NEGRO)
        self.pantalla.blit(texto, texto.get_rect(center=rect.center))

    def _texto(self, contenido: str, posicion: Point, color: Color = NEGRO) -> None:
        self.pantalla.blit(self.fuente.render(contenido, True, color), posicion)

    def _clasificar_copa(self, estado: EstadoPartida) -> str:
        maximo = estado.total_rondas * 100
        if estado.puntuacion >= maximo - 600:
            return "oro"
        if estado.puntuacion >= maximo - 1400:
            return "plata"
        return "bronce"


class JuegoBarrios:
    """Coordina el bucle de eventos y conecta dominio, interfaz y recursos."""

    def __init__(self, base: Path | None = None) -> None:
        self.config = Configuracion()
        pygame.init()
        self.pantalla = pygame.display.set_mode((self.config.ancho, self.config.alto))
        pygame.display.set_caption(self.config.titulo)
        self.recursos = GestorRecursos(base 
                                       or 
                                       (Path(sys._MEIPASS) 
                                        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS")
                                        else Path(__file__).resolve().parent)
                                        )
        self.estado = EstadoPartida.nueva(DatosBarrios.todos())
        self.interfaz = InterfazJuego(self.pantalla, self.recursos, self.config)
        self.botones = self._crear_botones()
        self.ejecutando = True

    def _crear_botones(self) -> tuple[BotonBarrio, ...]:
        barrios = DatosBarrios.todos()
        if len(barrios) > len(self.config.posiciones):
            raise ValueError("No hay posiciones suficientes para todos los barrios")
        return tuple(BotonBarrio(nombre, indice + 1, self.config.posiciones[indice]) for indice, nombre in enumerate(barrios))

    def ejecutar(self) -> None:
        reloj = pygame.time.Clock()
        while self.ejecutando:
            eventos = pygame.event.get()
            self._procesar_eventos_globales(eventos)
            if not self.ejecutando:
                break
            if self.estado.terminada:
                self._procesar_final(eventos)
            else:
                self._procesar_partida(eventos)
            pygame.display.flip()
            reloj.tick(60)
        pygame.quit()

    def _procesar_eventos_globales(self, eventos: list[pygame.event.Event]) -> None:
        """Procesa eventos que no dependen de la pantalla actual."""
        for evento in eventos:
            if evento.type == pygame.QUIT:
                self.ejecutando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    self.ejecutando = False
                elif evento.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()

    def _procesar_partida(self, eventos: list[pygame.event.Event]) -> None:
        self.interfaz.dibujar_partida(self.estado, self.botones)
        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN:
                self._procesar_click(evento.pos)

    def _procesar_click(self, posicion: Point) -> None:
        boton = next((item for item in self.botones if item.contiene(posicion)), None)
        if boton is None or self.estado.barrio_objetivo is None:
            return
        if boton.nombre == self.estado.barrio_objetivo:
            boton.color = (0, 255, 0)
            boton.activo = False
            self.estado.registrar_acierto(self.config.puntos_por_acierto)
            self.interfaz.reproducir("acierto")
        else:
            self.estado.registrar_fallo()
            boton.parpadear((255, 0, 0), pygame.time.get_ticks())
            self.interfaz.reproducir("fallo")
            if self.estado.intentos >= self.config.intentos_maximos:
                respuesta = next(item for item in self.botones if item.nombre == self.estado.barrio_objetivo)
                respuesta.color = (255, 0, 0)
                respuesta.activo = False
                self.estado.revelar_respuesta()

    def _procesar_final(self, eventos: list[pygame.event.Event]) -> None:
        boton_salir = self.interfaz.dibujar_final(self.estado)
        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN and boton_salir.collidepoint(evento.pos):
                self.ejecutando = False


def main() -> None:
    JuegoBarrios().ejecutar()


if __name__ == "__main__":
    main()
