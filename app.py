from database import (
    BookNotFoundError,
    DataValidationError,
    DatabaseConnectionError,
    KeyDBLibraryDB,
)


def mostrar_menu() -> None:
    print("\n" + "=" * 55)
    print("   BIBLIOTECA PERSONAL - MODULO 5 (KeyDB)")
    print("=" * 55)
    print("1. Agregar nuevo libro")
    print("2. Actualizar informacion de un libro")
    print("3. Eliminar libro existente")
    print("4. Ver listado de libros")
    print("5. Buscar libros")
    print("6. Salir")


def normalizar_estado(valor: str, permitir_vacio: bool = False):
    texto = valor.strip().lower()
    if permitir_vacio and texto == "":
        return None

    equivalencias = {
        "leido": "leído",
        "leído": "leído",
        "si": "leído",
        "sí": "leído",
        "1": "leído",
        "no leido": "no leído",
        "no leído": "no leído",
        "no": "no leído",
        "0": "no leído",
    }
    if texto in equivalencias:
        return equivalencias[texto]
    raise ValueError("Estado invalido. Use: leído o no leído.")


def mostrar_libros(libros: list[dict], advertencias: list[str] | None = None) -> None:
    if not libros:
        print("\nNo hay libros para mostrar.")
        if advertencias:
            print("Advertencias:")
            for advertencia in advertencias:
                print(f"- {advertencia}")
        return

    print("\nListado de libros:")
    print("-" * 55)
    for libro in libros:
        print(f"ID: {libro['id']}")
        print(f"Titulo: {libro['titulo']}")
        print(f"Autor: {libro['autor']}")
        print(f"Genero: {libro['genero']}")
        print(f"Estado de lectura: {libro['estado_lectura']}")
        print("-" * 55)

    if advertencias:
        print("Advertencias:")
        for advertencia in advertencias:
            print(f"- {advertencia}")


def opcion_agregar(db: KeyDBLibraryDB) -> None:
    print("\nAgregar nuevo libro")
    print("-" * 25)
    try:
        titulo = input("Titulo: ").strip()
        autor = input("Autor: ").strip()
        genero = input("Genero: ").strip()
        estado = normalizar_estado(input("Estado de lectura (leído/no leído): "))
        libro = db.add_book(titulo, autor, genero, estado)
        print(f"\nLibro agregado correctamente con ID {libro['id']}.")
    except (DataValidationError, ValueError) as error:
        print(f"\nError: {error}")


def opcion_actualizar(db: KeyDBLibraryDB) -> None:
    print("\nActualizar informacion de un libro")
    print("-" * 35)
    try:
        book_id = input("Ingrese el ID del libro a actualizar: ").strip()
        if not book_id.isdigit():
            print("El ID debe ser numerico.")
            return

        actual = db.get_book(int(book_id))
        print("\nDeje vacio el campo que no desea cambiar.")
        print(f"Titulo actual: {actual['titulo']}")
        nuevo_titulo = input("Nuevo titulo: ").strip()
        print(f"Autor actual: {actual['autor']}")
        nuevo_autor = input("Nuevo autor: ").strip()
        print(f"Genero actual: {actual['genero']}")
        nuevo_genero = input("Nuevo genero: ").strip()
        print(f"Estado actual: {actual['estado_lectura']}")
        estado_input = input("Nuevo estado (leído/no leído): ").strip()

        campos = {}
        if nuevo_titulo:
            campos["titulo"] = nuevo_titulo
        if nuevo_autor:
            campos["autor"] = nuevo_autor
        if nuevo_genero:
            campos["genero"] = nuevo_genero
        if estado_input:
            campos["estado_lectura"] = normalizar_estado(estado_input)

        if not campos:
            print("No se realizaron cambios.")
            return

        db.update_book(int(book_id), **campos)
        print("\nLibro actualizado correctamente.")
    except BookNotFoundError as error:
        print(f"\nError: {error}")
    except (DataValidationError, ValueError) as error:
        print(f"\nError: {error}")


def opcion_eliminar(db: KeyDBLibraryDB) -> None:
    print("\nEliminar libro existente")
    print("-" * 25)
    try:
        book_id = input("Ingrese el ID del libro a eliminar: ").strip()
        if not book_id.isdigit():
            print("El ID debe ser numerico.")
            return

        libro = db.get_book(int(book_id))
        confirmar = input(
            f"Confirma eliminar '{libro['titulo']}'? (s/n): "
        ).strip().lower()

        if confirmar != "s":
            print("Operacion cancelada.")
            return

        db.delete_book(int(book_id))
        print("Libro eliminado correctamente.")
    except BookNotFoundError as error:
        print(f"\nError: {error}")


def opcion_listar(db: KeyDBLibraryDB) -> None:
    print("\nVer listado de libros")
    print("-" * 23)
    libros, advertencias = db.list_books()
    mostrar_libros(libros, advertencias)


def opcion_buscar(db: KeyDBLibraryDB) -> None:
    print("\nBuscar libros")
    print("-" * 15)
    print("1. Buscar por titulo")
    print("2. Buscar por autor")
    print("3. Buscar por genero")

    opcion = input("Seleccione una opcion: ").strip()
    campos = {"1": "titulo", "2": "autor", "3": "genero"}

    if opcion not in campos:
        print("Opcion invalida.")
        return

    termino = input("Ingrese el termino de busqueda: ").strip()
    if not termino:
        print("Debe ingresar un termino de busqueda.")
        return

    libros, advertencias = db.search_books(campos[opcion], termino)
    if not libros:
        print("\nNo se encontraron resultados para la busqueda.")
        if advertencias:
            print("Advertencias:")
            for advertencia in advertencias:
                print(f"- {advertencia}")
        return

    mostrar_libros(libros, advertencias)


def main() -> None:
    try:
        db = KeyDBLibraryDB()
        db.connect()
    except DatabaseConnectionError as error:
        print(f"\nNo fue posible conectarse a KeyDB: {error}")
        print("Revise su archivo .env y que el servidor de KeyDB este en ejecucion.")
        return

    while True:
        mostrar_menu()
        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "1":
            opcion_agregar(db)
        elif opcion == "2":
            opcion_actualizar(db)
        elif opcion == "3":
            opcion_eliminar(db)
        elif opcion == "4":
            opcion_listar(db)
        elif opcion == "5":
            opcion_buscar(db)
        elif opcion == "6":
            print("\nPrograma finalizado correctamente.")
            break
        else:
            print("\nOpcion invalida. Intente nuevamente.")


if __name__ == "__main__":
    main()
