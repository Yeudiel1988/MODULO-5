# Módulo 5 - Biblioteca personal con KeyDB

## Descripción del proyecto
Este proyecto adapta la aplicación de biblioteca personal para utilizar **KeyDB** como sistema de almacenamiento principal, reemplazando MongoDB. Cada libro se guarda como un **objeto serializado en JSON** dentro de KeyDB, usando claves con el formato `libro:<id>`.

La aplicación es de línea de comandos y permite:

- Agregar nuevo libro
- Actualizar información de un libro
- Eliminar libro existente
- Ver listado de libros
- Buscar libros por título, autor o género
- Salir del programa

## Tecnologías utilizadas
- Python 3
- KeyDB
- redis-py
- python-dotenv

## Estructura del proyecto
```text
Modulo_5/
├── app.py
├── database.py
├── requirements.txt
├── .env.example
├── .gitignore
├── ejemplo_documento.json
├── README.md
├── entrega_plataforma.txt
└── pasos_para_subir_a_github.md
```

## Instalación de dependencias en Python
Abre una terminal en la carpeta del proyecto y ejecuta:

```bash
pip install -r requirements.txt
```

## Instalación y configuración de KeyDB

### Opción 1: usando Docker
Si tienes Docker instalado, puedes iniciar un contenedor de KeyDB para desarrollo con:

```bash
docker run -d --name keydb -p 6379:6379 eqalpha/keydb
```

### Opción 2: instalación local
Puedes instalar KeyDB localmente siguiendo la documentación oficial. KeyDB ofrece opciones de instalación mediante paquetes y compilación desde código fuente. Después de instalarlo, ejecuta el servidor con:

```bash
keydb-server
```

Si deseas usar un archivo de configuración:

```bash
keydb-server /ruta/a/keydb.conf
```

## Configuración de la conexión
Copia el archivo `.env.example` y renómbralo como `.env`.

Ejemplo:

```env
KEYDB_HOST=localhost
KEYDB_PORT=6379
KEYDB_DB=0
KEYDB_PASSWORD=
```

### Significado de las variables
- `KEYDB_HOST`: host del servidor de KeyDB
- `KEYDB_PORT`: puerto del servidor
- `KEYDB_DB`: base lógica a utilizar
- `KEYDB_PASSWORD`: contraseña, si aplica

## Cómo funciona el almacenamiento
Cada libro se almacena como un JSON serializado usando una clave única:

- `libro:1`
- `libro:2`
- `libro:3`

Ejemplo del documento almacenado:

```json
{
  "id": 1,
  "titulo": "Cien años de soledad",
  "autor": "Gabriel García Márquez",
  "genero": "Realismo mágico",
  "estado_lectura": "leído"
}
```

## Comandos y operaciones usadas
La aplicación utiliza operaciones clave-valor compatibles con KeyDB/Redis, como:

- `SET` para guardar libros
- `GET` para consultar un libro por ID
- `DEL` para eliminar un libro
- `SCAN` para recorrer los libros almacenados
- `INCR` para generar IDs consecutivos

## Ejecución del programa
Una vez configurado KeyDB y el archivo `.env`, ejecuta:

```bash
python app.py
```

## Ejemplos de entradas válidas

### Agregar libro
- Título: `El Principito`
- Autor: `Antoine de Saint-Exupéry`
- Género: `Fábula`
- Estado de lectura: `leído`

### Estado de lectura aceptado
- `leído`
- `leido`
- `no leído`
- `no leido`

## Manejo de errores implementado
La aplicación contempla errores comunes como:

- Error de conexión con KeyDB
- Campos vacíos
- Clave no encontrada
- Documento mal estructurado
- Búsquedas sin resultados

## Archivo importante
- `app.py`: menú interactivo principal
- `database.py`: conexión y operaciones CRUD con KeyDB
- `requirements.txt`: dependencias
- `.env.example`: variables de entorno
- `ejemplo_documento.json`: ejemplo del formato del libro

## Entrega
Para la entrega en la plataforma puedes compartir el enlace del repositorio GitHub donde se encuentre este proyecto.
