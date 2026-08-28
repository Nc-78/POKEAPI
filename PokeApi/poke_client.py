"""
poke_client.py

Módulo responsable EXCLUSIVAMENTE de la comunicación con la PokeAPI.

Aplica el principio de Separación de Responsabilidades (SoC):
esta clase no sabe nada sobre menús, impresión en consola ni formato
de datos para el usuario. Su única tarea es "hablar" con la API y
devolver datos crudos (o lanzar una excepción clara si algo falla).

También aplica Programación Defensiva: se anticipa a fallos de red,
timeouts, respuestas HTTP con error (404, 500, etc.) y respuestas con
formato inesperado, evitando que esos errores externos hagan colapsar
el programa completo.
"""

import logging

import requests

# Registro interno de errores (Error Logging), una de las tres
# estrategias clásicas de la programación defensiva.
logging.basicConfig(
    filename="poke_app.log",
    level=logging.WARNING,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


class PokeAPIConnectionError(Exception):
    """
    Excepción propia de la aplicación.

    En vez de dejar que el código cliente (el menú) tenga que conocer
    los detalles internos de la librería 'requests', envolvemos
    cualquier problema de red o de la API en esta excepción propia.
    Esto también respeta la regla de "manejar la excepción en el nivel
    de abstracción correcto": los errores de red se resuelven en esta
    capa, no en la capa de interfaz de usuario.
    """
    pass


class PokeAPIClient:
    """
    Cliente de red encargado de consumir la PokeAPI.

    Responsabilidad única: realizar peticiones HTTP y devolver JSON.
    No imprime nada por consola ni decide cómo se muestra la
    información al usuario final; eso es tarea de otra clase.
    """

    BASE_URL = "https://pokeapi.co/api/v2/pokemon"
    TIMEOUT_SEGUNDOS = 10

    def obtener_pokemon(self, nombre_o_id: str) -> dict:
        """
        Solicita a la PokeAPI los datos de un Pokémon por nombre o id.

        Precondición (estilo Diseño por Contrato): el identificador no
        puede ser un texto vacío, ya que la API rechazaría la petición
        de todas formas.

        Programación Defensiva: en lugar de asumir que la red y la API
        siempre van a responder bien, capturamos explícitamente cada
        tipo de fallo posible y lo traducimos a un mensaje entendible,
        registrando el detalle técnico en el log interno.
        """
        assert nombre_o_id and nombre_o_id.strip(), (
            "Precondición fallida: el nombre o id del Pokémon no puede "
            "estar vacío."
        )

        identificador = nombre_o_id.strip().lower()
        url = f"{self.BASE_URL}/{identificador}"

        try:
            respuesta = requests.get(url, timeout=self.TIMEOUT_SEGUNDOS)
            respuesta.raise_for_status()
            datos = respuesta.json()

        except requests.exceptions.Timeout as error:
            logging.warning(f"Timeout consultando '{identificador}': {error}")
            raise PokeAPIConnectionError(
                "La PokeAPI tardó demasiado en responder. Intenta de nuevo."
            ) from error

        except requests.exceptions.HTTPError as error:
            # Usamos error.response (que trae el propio objeto de la
            # excepción) en vez de la variable 'respuesta' de más
            # arriba. Es más prolijo: el editor ya no marca a
            # 'respuesta' como "posiblemente sin asignar", porque acá
            # dependemos únicamente de lo que trae el error.
            if error.response is not None and error.response.status_code == 404:
                logging.warning(f"Pokémon no encontrado: '{identificador}'")
                raise PokeAPIConnectionError(
                    f"No existe ningún Pokémon llamado o con id "
                    f"'{nombre_o_id}'."
                ) from error
            logging.error(f"Error HTTP consultando '{identificador}': {error}")
            raise PokeAPIConnectionError(
                "La PokeAPI respondió con un error. Intenta más tarde."
            ) from error

        except requests.exceptions.ConnectionError as error:
            logging.error(f"Falla de conexión consultando '{identificador}': {error}")
            raise PokeAPIConnectionError(
                "No se pudo conectar a internet o a la PokeAPI."
            ) from error

        except requests.exceptions.RequestException as error:
            # Red de seguridad final: cualquier otro fallo de 'requests'
            # que no hayamos anticipado explícitamente. Nunca lo dejamos
            # pasar en silencio (jamás un 'except: pass').
            logging.error(f"Error inesperado de red: {error}")
            raise PokeAPIConnectionError(
                "Ocurrió un error inesperado de conexión."
            ) from error

        # Postcondición: garantizamos que devolvemos siempre un diccionario.
        assert isinstance(datos, dict), (
            "Postcondición fallida: la respuesta de la API no es un JSON "
            "válido."
        )
        return datos