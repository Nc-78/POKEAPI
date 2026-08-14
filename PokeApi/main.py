"""
main.py

Punto de entrada del programa.

Este módulo actúa como "orquestador": conecta el cliente de la API
(poke_client.py) con la entidad de dominio (pokemon.py) y con el menú
de consola. A propósito NO contiene lógica de red ni lógica de
formateo de datos — esa separación es la aplicación práctica del
principio de Separación de Responsabilidades (SoC) con Alta Cohesión
y Bajo Acoplamiento: cada módulo hace una sola cosa y las tres clases
podrían modificarse por separado sin romper a las demás.
"""

import os
import webbrowser
from urllib.parse import quote

from poke_client import PokeAPIClient, PokeAPIConnectionError
from pokemon import Pokemon

# Nombre del archivo HTML que contiene la Pokédex web (buscador +
# menú de tipos). Debe estar en la misma carpeta que este script.
ARCHIVO_PAGINA_WEB = "pokedex.html"


def abrir_pokedex_web(consulta: str = "", tipo: str = "") -> None:
    """
    Abre la página pokedex.html en el navegador predeterminado.

    Separación de Responsabilidades: esta función solo se encarga de
    construir la ruta del archivo y pedirle al sistema operativo que
    lo abra; toda la lógica de búsqueda y de tipos vive del lado del
    HTML/JavaScript, no acá.

    Programación Defensiva: si el archivo HTML no existe en la carpeta
    (por ejemplo, porque alguien lo movió o lo borró), avisamos con un
    mensaje claro en vez de dejar que el programa falle sin explicación.
    """
    ruta_absoluta = os.path.join(os.path.dirname(os.path.abspath(__file__)), ARCHIVO_PAGINA_WEB)

    if not os.path.isfile(ruta_absoluta):
        print(
            f"⚠ No se encontró el archivo '{ARCHIVO_PAGINA_WEB}' en esta carpeta. "
            "Verificá que esté junto a main.py."
        )
        return

    parametros = []
    if consulta.strip():
        parametros.append(f"pokemon={quote(consulta.strip().lower())}")
    if tipo.strip():
        parametros.append(f"tipo={quote(tipo.strip().lower())}")

    url = f"file://{ruta_absoluta}"
    if parametros:
        url += "?" + "&".join(parametros)

    webbrowser.open(url)
    print("🌐 Abriendo la Pokédex en el navegador...")


def solicitar_busqueda(cliente: PokeAPIClient) -> None:
    """Pide un nombre/id al usuario y abre su ficha en la Pokédex web."""
    entrada = input("\nIngresá el nombre o número del Pokémon: ").strip()

    # Programación Defensiva ante la entrada del usuario (factor
    # externo incontrolable): si viene vacía, avisamos y salimos de
    # la función sin intentar la petición.
    if not entrada:
        print("⚠ No ingresaste ningún dato. Volviendo al menú.")
        return

    try:
        # Seguimos validando la existencia del Pokémon desde Python
        # (consumo real de la API + manejo de errores en esta capa),
        # y recién si todo está OK abrimos la página con el resultado.
        datos_crudos = cliente.obtener_pokemon(entrada)
        pokemon = Pokemon(datos_crudos)
        print(f"✔ {pokemon.nombre} encontrado. Abriendo su ficha en el navegador...")
        abrir_pokedex_web(consulta=entrada)

    except PokeAPIConnectionError as error:
        # Error controlado proveniente de la capa de red: mostramos un
        # mensaje amigable, NUNCA el traceback técnico crudo.
        print(f"⚠ {error}")

    except ValueError as error:
        # Error controlado proveniente de la capa de dominio (datos
        # incompletos o mal formados).
        print(f"⚠ {error}")


def solicitar_exploracion_por_tipo() -> None:
    """Pide un tipo de Pokémon y abre la Pokédex web mostrando esa lista."""
    tipo = input(
        "\nIngresá un tipo (agua, fuego, planta, electrico, veneno...): "
    ).strip()

    if not tipo:
        print("⚠ No ingresaste ningún tipo. Volviendo al menú.")
        return

    abrir_pokedex_web(tipo=tipo)


def mostrar_menu() -> None:
    print("\n" + "-" * 40)
    print("  POKÉDEX")
    print("-" * 40)
    print("1. Buscar un Pokémon")
    print("2. Explorar por tipo")
    print("3. Salir")


def main() -> None:
    cliente = PokeAPIClient()

    while True:
        mostrar_menu()
        opcion = input("Elegí una opción: ").strip()

        # Nuevamente, EAFP/DRY: en vez de encadenar múltiples 'if' con
        # validaciones repetidas, delegamos y solo distinguimos las
        # opciones válidas.
        if opcion == "1":
            solicitar_busqueda(cliente)
        elif opcion == "2":
            solicitar_exploracion_por_tipo()
        elif opcion == "3":
            print("¡Hasta luego, entrenador!")
            break
        else:
            print("⚠ Opción inválida. Elegí 1, 2 o 3.")


if __name__ == "__main__":
    main()