# Acortador de URLs — FastAPI & MySQL

## Descripción
Este proyecto es un acortador de URLs desarrollado con FastAPI y MySQL. Permite a los usuarios crear URLs cortas protegidas mediante autenticación JWT y almacenamiento seguro de contraseñas (bcrypt). Todos los endpoints relevantes requieren autenticación.

---

## Requisitos previos
- Python 3.10+
- MySQL o MariaDB
- pip
- Git

---

## Instalación y configuración local
1. **Clona el repositorio:**
	 ```bash
	 git clone https://github.com/al2253002481-png/Acortador-de-url.git
	 cd Acortador-de-url/ejercicio2
	 ```
2. **Crea y activa un entorno virtual:**
	 ```bash
	 python3 -m venv venv
	 source venv/bin/activate
	 ```
3. **Instala dependencias:**
	 ```bash
	 pip install -r requirements.txt
	 ```
4. **Configura las variables de entorno:**
	 - Crea un archivo `.env` en la raíz con:
		 ```env
		 JWT_key=tu_clave_secreta
		 JWT_ALGORITHM=HS256
		 DB_HOST=localhost
		 DB_PORT=3306
		 DB_USER=usuario
		 DB_PASSWORD=contraseña
		 DB_NAME=nombre_basedatos
		 ```
5. **Carga la estructura de la base de datos:**
	 - Importa el archivo `DataBase_Dump/basedatos.sql` en tu instancia de MySQL.
6. **Ejecuta el servidor:**
	 ```bash
	 uvicorn app.api.main:app --reload
	 ```

---

## Estructura de la base de datos
- **Usuarios**
	- id (PK)
	- nombre
	- correo
	- password (hash)
	- rol
- **URLs**
	- id (PK)
	- urlChica
	- urlLarga
	- fecha_creacion
	- veses_abierta
	- id_usuarios (FK)

> Consulta el archivo `DataBase_Dump/basedatos.sql` para detalles exactos de los campos y relaciones.

---

## Seguridad
### Autenticación JWT
- Todos los endpoints (excepto registro y login) requieren JWT.
- El token se envía en el header `Authorization: Bearer <token>`.
- El JWT contiene: id, nombre, correo, rol, expiración (2 horas).

### Hash de contraseñas
- Se utiliza bcrypt para almacenar contraseñas de forma segura.
- Nunca se guarda la contraseña en texto plano.

---

## Endpoints de la API

### Usuarios

#### Crear usuario
- **POST** `/api/v1/usuarios/createuser`
- **Autenticación:** No requerida
- **Body:**
	```json
	{
		"nombre": "Santiago",
		"correo": "santiago@gmail.com",
		"password": "Sansan5%"
	}
	```
- **Respuesta exitosa:**
	```json
	{
		"code": 201,
		"message": "El usuario se ha creado",
		"details": "El usuario se ha creado exitosamente y ahora puedes iniciar sesion y usar los servicios"
	}
	```

#### Login
- **POST** `/api/v1/usuarios/login`
- **Autenticación:** No requerida
- **Body:**
	```json
	{
		"correo": "santiago@gmail.com",
		"password": "Sansan5%"
	}
	```
- **Respuesta exitosa:**
	```json
	{
		"code": 202,
		"message": "El usuario se ha logiado exitosamente",
		"details": "El usuario se ha verificado y se ha creado el token jwt para proximas peticiones con expiracion de 2 horas",
		"token": "<jwt>"
	}
	```

### URLs

#### Crear URL corta
- **POST** `/api/v1/urls/createURl`
- **Autenticación:** Requerida (JWT)
- **Body:**
	```json
	{
		"url": "https://www.ejemplo.com/pagina/larga"
	}
	```
- **Respuesta exitosa:**
	```json
	{
		"URL_CORTA: ": "abc123",
		"URL_LARGA: ": "https://www.ejemplo.com/pagina/larga",
		"STATUS: ": "La url se ha creado y insertado correctamente"
	}
	```

#### Redirigir URL corta
- **GET** `/api/v1/urls/verifyURL?url=abc123`
- **Autenticación:** Requerida (JWT)
- **Respuesta:** Redirección HTTP 307 a la URL larga

#### Informe de URLs
- **GET** `/api/v1/urls/InformeURLs`
- **Autenticación:** Requerida (JWT, rol usuario)
- **Respuesta:**
	```json
	{
		"total_urls_creadas": 15,
		"total_redirects": 342,
		"url_mas_usada": "abc123",
		"ultimas_urls": ["xyz789", "def456", "ghi012"]
	}
	```

#### URLs creadas por usuario
- **GET** `/api/v1/urls/urlscreadas`
- **Autenticación:** Requerida (JWT)
- **Respuesta:**
	```json
	{
		"total_urls_creadas": 5,
		"urls": [
			{
				"id": 1,
				"urlChica": "abc123",
				"urlLarga": "https://example.com/long/url",
				"fecha_creacion": "2024-04-20 10:30:45",
				"veses_abierta": 12,
				"id_usuarios": 1
			}
		]
	}
	```

---

## Matriz de seguridad

| Endpoint                        | Método | Autenticación | Rol requerido |
|----------------------------------|--------|---------------|--------------|
| /usuarios/createuser             | POST   | No            | -            |
| /usuarios/login                  | POST   | No            | -            |
| /urls/createURl                  | POST   | Sí (JWT)      | usuario      |
| /urls/verifyURL                  | GET    | Sí (JWT)      | usuario      |
| /urls/InformeURLs                | GET    | Sí (JWT)      | admin        |
| /urls/urlscreadas                | GET    | Sí (JWT)      | usuario      |

---

## Notas adicionales
- El token JWT expira a las 2 horas.
- Si el token es inválido o expirado, se retorna 401.
- Las contraseñas nunca se almacenan en texto plano.
- El sistema asocia cada URL corta al usuario autenticado.

---

## Contacto
Para dudas o contribuciones, abre un issue en el repositorio.
