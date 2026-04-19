import json
import os
from dataclasses import dataclass
from json import JSONDecodeError

import redis
from dotenv import load_dotenv
from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import RedisError


class DatabaseConnectionError(Exception):
    """Error al conectarse a KeyDB."""


class DataValidationError(Exception):
    """Error de validacion de datos."""


class BookNotFoundError(Exception):
    """El libro no existe."""


class DocumentStructureError(Exception):
    """El documento almacenado tiene una estructura invalida."""


@dataclass
class KeyDBConfig:
    host: str
    port: int
    db: int
    password: str | None


class KeyDBLibraryDB:
    VALID_STATES = {"leído", "no leído"}
    REQUIRED_FIELDS = {"id", "titulo", "autor", "genero", "estado_lectura"}

    def __init__(self) -> None:
        load_dotenv()
        self.config = KeyDBConfig(
            host=os.getenv("KEYDB_HOST", "localhost"),
            port=int(os.getenv("KEYDB_PORT", "6379")),
            db=int(os.getenv("KEYDB_DB", "0")),
            password=os.getenv("KEYDB_PASSWORD") or None,
        )
        self.client: redis.Redis | None = None

    def connect(self) -> None:
        try:
            self.client = redis.Redis(
                host=self.config.host,
                port=self.config.port,
                db=self.config.db,
                password=self.config.password,
                decode_responses=True,
            )
            self.client.ping()
        except (RedisConnectionError, RedisError, ValueError) as error:
            raise DatabaseConnectionError(str(error)) from error

    def _require_client(self) -> redis.Redis:
        if self.client is None:
            raise DatabaseConnectionError("La conexion con KeyDB no ha sido inicializada.")
        return self.client

    def _book_key(self, book_id: int) -> str:
        return f"libro:{book_id}"

    def _normalize_text(self, value: str, field_name: str) -> str:
        text = value.strip()
        if not text:
            raise DataValidationError(f"El campo '{field_name}' no puede estar vacio.")
        return text

    def _validate_state(self, state: str) -> str:
        value = state.strip().lower()
        mapping = {
            "leido": "leído",
            "leído": "leído",
            "no leido": "no leído",
            "no leído": "no leído",
        }
        if value not in mapping:
            raise DataValidationError("El estado de lectura debe ser 'leído' o 'no leído'.")
        return mapping[value]

    def _validate_book_fields(self, data: dict, partial: bool = False) -> dict:
        validated = {}

        if "titulo" in data:
            validated["titulo"] = self._normalize_text(data["titulo"], "titulo")
        elif not partial:
            raise DataValidationError("El titulo es obligatorio.")

        if "autor" in data:
            validated["autor"] = self._normalize_text(data["autor"], "autor")
        elif not partial:
            raise DataValidationError("El autor es obligatorio.")

        if "genero" in data:
            validated["genero"] = self._normalize_text(data["genero"], "genero")
        elif not partial:
            raise DataValidationError("El genero es obligatorio.")

        if "estado_lectura" in data:
            validated["estado_lectura"] = self._validate_state(data["estado_lectura"])
        elif not partial:
            raise DataValidationError("El estado de lectura es obligatorio.")

        return validated

    def _deserialize_book(self, raw_value: str, key_name: str = "") -> dict:
        try:
            book = json.loads(raw_value)
        except JSONDecodeError as error:
            raise DocumentStructureError(
                f"El documento almacenado en '{key_name}' no es un JSON valido."
            ) from error

        if not isinstance(book, dict):
            raise DocumentStructureError(
                f"El documento almacenado en '{key_name}' debe ser un objeto JSON."
            )

        missing = self.REQUIRED_FIELDS - set(book.keys())
        if missing:
            raise DocumentStructureError(
                f"El documento almacenado en '{key_name}' no tiene todos los campos requeridos."
            )

        if not isinstance(book["id"], int):
            raise DocumentStructureError(
                f"El campo 'id' del documento '{key_name}' debe ser numerico."
            )

        if book["estado_lectura"] not in self.VALID_STATES:
            raise DocumentStructureError(
                f"El estado de lectura del documento '{key_name}' es invalido."
            )

        return book

    def add_book(self, titulo: str, autor: str, genero: str, estado_lectura: str) -> dict:
        client = self._require_client()
        data = self._validate_book_fields(
            {
                "titulo": titulo,
                "autor": autor,
                "genero": genero,
                "estado_lectura": estado_lectura,
            }
        )

        try:
            book_id = int(client.incr("contador:libros"))
            book = {"id": book_id, **data}
            client.set(self._book_key(book_id), json.dumps(book, ensure_ascii=False))
            return book
        except RedisError as error:
            raise DatabaseConnectionError(str(error)) from error

    def get_book(self, book_id: int) -> dict:
        client = self._require_client()
        raw_value = client.get(self._book_key(book_id))
        if raw_value is None:
            raise BookNotFoundError("No se encontro un libro con ese ID.")
        return self._deserialize_book(raw_value, self._book_key(book_id))

    def list_books(self) -> tuple[list[dict], list[str]]:
        client = self._require_client()
        books: list[dict] = []
        warnings: list[str] = []

        try:
            for key in client.scan_iter(match="libro:*"):
                raw_value = client.get(key)
                if raw_value is None:
                    continue
                try:
                    books.append(self._deserialize_book(raw_value, key))
                except DocumentStructureError as error:
                    warnings.append(str(error))
        except RedisError as error:
            raise DatabaseConnectionError(str(error)) from error

        books.sort(key=lambda item: item["id"])
        return books, warnings

    def search_books(self, field: str, query: str) -> tuple[list[dict], list[str]]:
        if field not in {"titulo", "autor", "genero"}:
            raise DataValidationError("El campo de busqueda no es valido.")

        books, warnings = self.list_books()
        query_normalized = query.strip().lower()

        filtered = [
            book
            for book in books
            if query_normalized in str(book[field]).strip().lower()
        ]
        return filtered, warnings

    def update_book(self, book_id: int, **fields) -> dict:
        client = self._require_client()
        current = self.get_book(book_id)

        validated = self._validate_book_fields(fields, partial=True)
        if not validated:
            raise DataValidationError("Debe indicar al menos un campo para actualizar.")

        current.update(validated)

        try:
            client.set(self._book_key(book_id), json.dumps(current, ensure_ascii=False))
        except RedisError as error:
            raise DatabaseConnectionError(str(error)) from error

        return current

    def delete_book(self, book_id: int) -> None:
        client = self._require_client()
        try:
            deleted = client.delete(self._book_key(book_id))
            if deleted == 0:
                raise BookNotFoundError("No se encontro un libro con ese ID.")
        except RedisError as error:
            raise DatabaseConnectionError(str(error)) from error
