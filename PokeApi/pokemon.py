"""
pokemon.py

Módulo responsable ÚNICAMENTE de representar y formatear la entidad
"Pokémon" a partir del JSON crudo que llega desde la API.

Separación de Responsabilidades (SoC): esta clase no sabe nada sobre
'requests', URLs, ni timeouts de red. Solo recibe un diccionario ya
descargado y se encarga de darle sentido para mostrarlo al usuario.
Si mañana cambiamos de PokeAPI a otra fuente de datos, solo esta
clase (o su forma de construirse) debería cambiar, no el cliente HTTP.
"""


class Pokemon:
    """Representa de forma amigable los datos de un Pokémon."""

    def __init__(self, datos_crudos: dict):
        self._datos = datos_crudos

        # Estilo EAFP: en vez de revisar con 'if' clave por clave si
        # existe cada campo (LBYL), intentamos acceder directamente y
        # reaccionamos si falta algo. Esto es más pythonico y evita
        # cadenas interminables de 'if "x" in datos'.
        try:
            self.nombre = datos_crudos["name"].capitalize()
            self.id_nacional = datos_crudos["id"]
            self.altura_m = datos_crudos["height"] / 10  # decímetros -> metros
            self.peso_kg = datos_crudos["weight"] / 10   # hectogramos -> kg
            self.tipos = [
                tipo_info["type"]["name"] for tipo_info in datos_crudos["types"]
            ]
            self.habilidades = [
                hab_info["ability"]["name"] for hab_info in datos_crudos["abilities"]
            ]
        except KeyError as campo_faltante:
            # Programación Defensiva: si la API cambia su formato o
            # devuelve datos incompletos, no queremos que el programa
            # colapse con un traceback feo. Convertimos el problema en
            # un error propio y comprensible.
            raise ValueError(
                f"Los datos del Pokémon llegaron incompletos "
                f"(falta el campo {campo_faltante})."
            ) from campo_faltante

    def mostrar_ficha(self) -> str:
        """Devuelve un texto formateado, listo para imprimir en consola."""
        lineas = [
            f"\n{'=' * 40}",
            f"  #{self.id_nacional} - {self.nombre}",
            f"{'=' * 40}",
            f"  Altura: {self.altura_m} m",
            f"  Peso:   {self.peso_kg} kg",
            f"  Tipo(s): {', '.join(self.tipos)}",
            f"  Habilidades: {', '.join(self.habilidades)}",
            f"{'=' * 40}",
        ]
        return "\n".join(lineas)