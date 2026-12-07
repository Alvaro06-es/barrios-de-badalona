# Barrios de Badalona

Juego educativo de memoria para aprender a localizar los barrios del municipio de Badalona sobre un mapa. El jugador debe identificar el barrio que aparece indicado en pantalla haciendo clic sobre su posición numerada.

## Características

- Interfaz gráfica creada con [Pygame](https://www.pygame.org/).
- Mapa de Badalona con botones numerados para los barrios.
- 34 barrios organizados en 6 grupos o distritos.
- Sistema de puntuación: cada acierto puede dar hasta 100 puntos.
- Penalización progresiva cuando se necesitan varios intentos.
- Máximo de 4 errores por ronda; después se revela la respuesta.
- Efectos de sonido para aciertos y errores.
- Pantalla final con clasificación de copa: oro, plata o bronce.

## Requisitos

- Python 3.10 o posterior.
- Pygame.
- Los archivos de la carpeta `Multimedia`, que deben mantenerse junto al programa.

## Instalación

Desde la carpeta del proyecto, se recomienda crear un entorno virtual:

```powershell
python -m venv .venv
\.venv\Scripts\Activate.ps1
```

Instala la dependencia principal:

```powershell
python -m pip install pygame
```

Si PowerShell impide activar el entorno virtual, puede ejecutarse directamente el intérprete incluido en él:

```powershell
.\.venv\Scripts\python.exe -m pip install pygame
```

## Cómo ejecutar el juego

Con el entorno virtual activado:

```powershell
python barrios_de_badalona.py
```

O sin activar el entorno virtual:

```powershell
.\.venv\Scripts\python.exe barrios_de_badalona.py
```

Se abrirá una ventana de 1200 × 1000 píxeles. En cada ronda aparecerá el nombre de un barrio en la parte superior; hay que hacer clic en el botón numerado que corresponde a su ubicación en el mapa.

## Controles

- **Clic izquierdo:** seleccionar un barrio.
- **Esc:** salir del juego.
- **F11:** activar o desactivar el modo de pantalla completa.
- **Salir:** cerrar la aplicación desde la pantalla final.

## Reglas y puntuación

La partida contiene una ronda por cada barrio. Un acierto sin errores concede 100 puntos. Si se ha fallado antes, los puntos del acierto se reducen según el número de intentos realizados. Al alcanzar cuatro fallos, la ronda termina, se marca la respuesta correcta en rojo y comienza la siguiente.

Al finalizar, la puntuación determina la copa obtenida:

- **Oro:** puntuación igual o superior al máximo posible menos 600 puntos.
- **Plata:** puntuación igual o superior al máximo posible menos 1400 puntos.
- **Bronce:** cualquier puntuación inferior.

## Recursos multimedia

La carpeta `Multimedia` debe estar en el mismo directorio que el script. Contiene:

- `mapa_modificado.png`: mapa utilizado como fondo.
- `copa_oro.png`, `copa_plata.png` y `copa_bornce.png`: imágenes de las copas finales.
- `Acierto.mp3`: sonido de respuesta correcta.
- `Error.mp3`: sonido de respuesta incorrecta.

El nombre `copa_bornce.png` se conserva tal como aparece en el código y en la carpeta del proyecto.

## Crear una versión ejecutable

El proyecto incluye el archivo `barrios_de_badalona.spec` para generar una versión distribuible con PyInstaller. Instala PyInstaller y ejecuta:

```powershell
python -m pip install pyinstaller
pyinstaller barrios_de_badalona.spec
```

El resultado se generará dentro de `build` y `dist`. El archivo `.spec` incluye automáticamente la carpeta `Multimedia`, por lo que debe utilizarse ese archivo al empaquetar el juego.

## Estructura del proyecto

```text
Barrios de badalona/
├── barrios_de_badalona.py       # Código principal del juego
├── barrios_de_badalona.spec     # Configuración de PyInstaller
├── Multimedia/                  # Imágenes y sonidos
├── build/                       # Archivos temporales de compilación
└── dist/                        # Aplicación generada por PyInstaller
```

## Modificar el juego

La información principal se encuentra en `barrios_de_badalona.py`:

- `Configuracion`: tamaño de la ventana, intentos máximos, puntuación y posiciones.
- `DatosBarrios`: listado de barrios agrupados por distrito.
- `GestorRecursos`: carga las imágenes y los sonidos de `Multimedia`.
- `EstadoPartida`: controla rondas, intentos y puntuación.
- `InterfazJuego`: dibuja la partida y la pantalla final.
- `JuegoBarrios`: coordina los eventos y el bucle principal.

Cuando se añadan o eliminen barrios, también deben revisarse las posiciones de `Configuracion` para que haya una posición disponible por cada barrio.

## Solución de problemas

### No se encuentra Pygame

Comprueba que el entorno virtual está activado o instala la dependencia con:

```powershell
python -m pip install pygame
```

### No se encuentra un recurso multimedia

Verifica que la carpeta `Multimedia` está junto a `barrios_de_badalona.py` y que conserva exactamente los nombres de los archivos, incluidas mayúsculas, minúsculas y extensiones.

### La ventana no se abre correctamente

Comprueba que estás ejecutando el juego en un equipo con entorno gráfico. Pygame necesita acceso a una pantalla y a un dispositivo de audio para mostrar el juego y reproducir los sonidos.

## Autor

Proyecto realizado por Álvaro García.
