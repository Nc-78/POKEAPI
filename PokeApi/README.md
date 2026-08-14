# Pokédex en Consola

Programa en Python que consume la [PokeAPI](https://pokeapi.co/) para
mostrar información de Pokémon (altura, peso, tipos y habilidades)
mediante un menú interactivo en la terminal.

## Instalación y ejecución

```bash
pip install requests
python main.py
```

## Estructura del proyecto

| Archivo | Responsabilidad |
|---|---|
| `poke_client.py` | Clase `PokeAPIClient`: se conecta a la PokeAPI, maneja errores de red y devuelve JSON crudo. |
| `pokemon.py` | Clase `Pokemon`: transforma el JSON crudo en una entidad legible y la formatea para mostrarla. |
| `main.py` | Orquesta el menú de consola, conectando las otras dos clases. |

## Justificación de Código Limpio (Capítulo 3)

### 1. Programación Defensiva

`PokeAPIClient.obtener_pokemon()` no asume que la red o la API van a
responder siempre bien. Captura por separado `Timeout`, `HTTPError`
(distinguiendo el caso 404 de "Pokémon no encontrado"),
`ConnectionError` y cualquier otro `RequestException`, registrando el
detalle técnico en `poke_app.log` (Error Logging) y traduciendo cada
fallo a una excepción propia (`PokeAPIConnectionError`) con un mensaje
entendible para el usuario. Nunca se usa un `except` vacío o silencioso.
De forma similar, `Pokemon.__init__` captura `KeyError` si la API
devuelve datos incompletos, evitando que el programa colapse con un
traceback.

### 2. Separación de Responsabilidades (SoC)

El proyecto está dividido en tres módulos con una única
responsabilidad cada uno:

- `PokeAPIClient` solo sabe de peticiones HTTP.
- `Pokemon` solo sabe de representar y formatear datos de dominio.
- `main.py` solo orquesta el menú, sin conocer detalles de red ni de
  formateo.

Esto da **alta cohesión** (cada clase agrupa código relacionado con un
solo propósito) y **bajo acoplamiento** (se podría cambiar la fuente
de datos, por ejemplo a otra API, modificando solo `PokeAPIClient`,
sin tocar `Pokemon` ni `main.py`).

### 3. Estilo EAFP

En `Pokemon.__init__` se accede directamente a las claves del
diccionario dentro de un bloque `try` (`datos_crudos["name"]`, etc.)
en lugar de verificar previamente con `if "name" in datos_crudos`
(estilo LBYL), siguiendo la filosofía "más fácil pedir perdón que
pedir permiso" propia de Python.