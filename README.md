# UCOM Credit Check API

![FastAPI](https://img.shields.io/badge/FastAPI-0.116-green)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![OpenAPI](https://img.shields.io/badge/OpenAPI-3.1-orange)
![License](https://img.shields.io/badge/License-Academic-lightgrey)

## Descripción

UCOM Credit Check API es una API REST desarrollada con **FastAPI** que simula un sistema de verificación de crédito empresarial.

El proyecto fue desarrollado como trabajo práctico para la asignatura **Integración de Sistemas I**, aplicando el enfoque **API First** mediante una especificación OpenAPI 3.1 enriquecida con ejemplos, descripciones y autenticación mediante Bearer Token.

---

# Objetivos

- Registrar empresas.
- Registrar cuentas empresariales.
- Ejecutar verificaciones de crédito.
- Generar recomendaciones de límite de gasto.
- Generar recomendaciones de descuento.
- Consultar el historial de verificaciones.
- Proteger todos los endpoints mediante autenticación.

---

# Tecnologías utilizadas

- Python 3.13
- FastAPI
- Uvicorn
- Pydantic
- OpenAPI 3.1
- Swagger UI
- ReDoc
- Postman

---

# Arquitectura

```
Cliente
│
├── Swagger UI
├── ReDoc
└── Postman
        │
        ▼
FastAPI
        │
        ▼
Servicios
│
├── Companies
├── Accounts
├── Credit Check
└── Credit History
```

---

# Seguridad

La API utiliza autenticación mediante **Bearer Token**.

Token utilizado durante el desarrollo:

```
ucom-secret-token-2026
```

Todos los endpoints de negocio requieren autenticación.

---

# Endpoints

## General

| Método | Endpoint | Descripción |
|---------|----------|-------------|
| GET | / | Información de la API |
| GET | /openapi.yaml | Especificación OpenAPI |

---

## Companies

| Método | Endpoint |
|---------|----------|
| POST | /companies |
| GET | /companies |
| GET | /companies/{company_id} |

---

## Accounts

| Método | Endpoint |
|---------|----------|
| POST | /accounts |
| GET | /accounts |

---

## Credit Check

| Método | Endpoint |
|---------|----------|
| POST | /credit-check |

---

## Credit History

| Método | Endpoint |
|---------|----------|
| GET | /credit-history/{company_name} |

---

# Instalación

Clonar el repositorio

```bash
git clone https://github.com/TU-USUARIO/ucom-credit-check-api.git
```

Ingresar al proyecto

```bash
cd ucom-credit-check-api
```

Crear entorno virtual

```bash
python -m venv venv
```

Activar entorno

Windows

```bash
venv\Scripts\activate
```

Instalar dependencias

```bash
pip install -r requirements.txt
```

---

# Ejecutar la aplicación

```bash
uvicorn app.main:app --reload
```

---

# Documentación

Swagger UI

```
http://127.0.0.1:8000/docs
```

ReDoc

```
http://127.0.0.1:8000/redoc
```

OpenAPI YAML

```
http://127.0.0.1:8000/openapi.yaml
```

---

# Flujo de uso

1. Registrar una empresa.
2. Registrar una cuenta.
3. Ejecutar una verificación de crédito.
4. Consultar el historial de verificaciones.

---

# Ejemplo de verificación

Solicitud

```json
{
    "companyName": "UCOM Technologies"
}
```

Respuesta

```json
{
    "companyName": "UCOM Technologies",
    "creditScore": 8,
    "recommendedSpendingLimit": 15000,
    "recommendedDiscountPercentage": 12
}
```

---

# Estado del proyecto

- API REST funcional
- Documentación OpenAPI 3.1
- Swagger UI
- ReDoc
- Bearer Token
- Validaciones
- Historial de verificaciones
- Colección Postman

---

# Autor

**Hernan Silgueira**

Trabajo práctico desarrollado para la materia **Integración de Sistemas I**.

Año: **2026**