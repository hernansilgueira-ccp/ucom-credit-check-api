from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4
import secrets

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field


# ---------------------------------------------------------
# Configuración general
# ---------------------------------------------------------

app = FastAPI(
    title="UCOM Credit Check API",
    description=(
        "API REST para registrar empresas y cuentas, realizar "
        "verificaciones de crédito y consultar su historial."
    ),
    version="1.0.0",
    contact={
        "name": "Hernan Silgueira"
    },
    license_info={
        "name": "Uso académico"
    }
)

BASE_DIR = Path(__file__).resolve().parent.parent
OPENAPI_YAML_PATH = BASE_DIR / "openapi.yaml"

STATIC_TOKEN = "ucom-secret-token-2026"

# auto_error=False permite devolver nuestro propio error 401
security = HTTPBearer(auto_error=False)


# ---------------------------------------------------------
# Seguridad
# ---------------------------------------------------------

def verify_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(security)
) -> str:
    """
    Verifica que el encabezado Authorization contenga un Bearer Token válido.
    """

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token no proporcionado",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Esquema de autenticación inválido",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not secrets.compare_digest(credentials.credentials, STATIC_TOKEN):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o no autorizado",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return credentials.credentials


# ---------------------------------------------------------
# Modelos
# ---------------------------------------------------------

class CompanyCreate(BaseModel):
    companyName: str = Field(
        min_length=2,
        max_length=120,
        examples=["UCOM Technologies"]
    )
    streetAddress: str = Field(
        min_length=3,
        examples=["Av. Mariscal López 1234"]
    )
    city: str = Field(
        min_length=2,
        examples=["Asunción"]
    )
    stateProvince: str = Field(
        min_length=2,
        examples=["Central"]
    )
    postalCode: str = Field(
        min_length=2,
        examples=["1209"]
    )
    country: str = Field(
        min_length=2,
        examples=["Paraguay"]
    )
    phone: str = Field(
        min_length=6,
        examples=["+59521456123"]
    )
    email: str = Field(
        min_length=5,
        examples=["contacto@ucom.com.py"]
    )
    status: Literal["ACTIVE", "INACTIVE"] = "ACTIVE"


class Company(CompanyCreate):
    id: str = Field(
        examples=["14b758d8-357c-4c8f-a9e2-c6055cc8ab30"]
    )


class AccountCreate(BaseModel):
    companyId: str = Field(
        min_length=1,
        examples=["14b758d8-357c-4c8f-a9e2-c6055cc8ab30"]
    )
    division: str = Field(
        min_length=2,
        max_length=100,
        examples=["Corporate"]
    )
    spendingLimit: float = Field(
        default=5000,
        ge=0,
        examples=[5000]
    )
    discountPercentage: float = Field(
        default=5,
        ge=0,
        le=100,
        examples=[5]
    )
    status: Literal["ACTIVE", "INACTIVE", "BLOCKED"] = "ACTIVE"


class Account(AccountCreate):
    id: str = Field(
        examples=["9c44dbd0-f75b-41ab-85d3-a4a6acd2db19"]
    )


class CreditRequest(BaseModel):
    companyName: str = Field(
        min_length=2,
        max_length=120,
        examples=["UCOM Technologies"]
    )


class CreditResponse(BaseModel):
    companyName: str = Field(examples=["UCOM Technologies"])
    creditScore: int = Field(ge=1, le=10, examples=[8])
    recommendedSpendingLimit: float = Field(ge=0, examples=[15000])
    recommendedDiscountPercentage: float = Field(
        ge=0,
        le=100,
        examples=[12]
    )


class CreditHistory(BaseModel):
    id: str = Field(
        examples=["a70d4dc1-a855-44ef-8a41-81c4995a0037"]
    )
    companyName: str = Field(examples=["UCOM Technologies"])
    requestDate: datetime = Field(
        examples=["2026-06-28T14:35:00-03:00"]
    )
    creditScore: int = Field(ge=1, le=10, examples=[8])


# ---------------------------------------------------------
# Almacenamiento temporal en memoria
# ---------------------------------------------------------

companies: list[Company] = []
accounts: list[Account] = []
credit_history: list[CreditHistory] = []


# ---------------------------------------------------------
# Funciones auxiliares
# ---------------------------------------------------------

def find_company_by_id(company_id: str) -> Company | None:
    return next(
        (company for company in companies if company.id == company_id),
        None
    )


def find_company_by_name(company_name: str) -> Company | None:
    normalized_name = company_name.strip().lower()

    return next(
        (
            company
            for company in companies
            if company.companyName.strip().lower() == normalized_name
        ),
        None
    )


def calculate_credit_score(company_name: str) -> int:
    """
    Algoritmo académico simplificado.

    Genera una calificación entre 1 y 10 a partir de la longitud
    del nombre de la empresa. En una solución real, el método
    utilizaría información financiera e historial de pagos.
    """
    return (len(company_name.strip()) % 10) + 1


def get_paraguay_datetime() -> datetime:
    paraguay_timezone = timezone(timedelta(hours=-3))
    return datetime.now(paraguay_timezone)


# ---------------------------------------------------------
# Endpoints generales
# ---------------------------------------------------------

@app.get(
    "/",
    tags=["General"],
    summary="Consultar información general"
)
def home():
    return {
        "message": "UCOM Credit Check API",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapiYaml": "/openapi.yaml"
    }


@app.get(
    "/openapi.yaml",
    tags=["General"],
    summary="Obtener especificación OpenAPI YAML",
    include_in_schema=False
)
def get_openapi_yaml():
    if not OPENAPI_YAML_PATH.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el archivo openapi.yaml"
        )

    return FileResponse(
        path=OPENAPI_YAML_PATH,
        media_type="application/yaml",
        filename="openapi.yaml"
    )


# ---------------------------------------------------------
# Endpoints de empresas
# ---------------------------------------------------------

@app.post(
    "/companies",
    tags=["Companies"],
    summary="Registrar una empresa",
    description="Registra una nueva empresa y genera un identificador UUID.",
    response_model=Company,
    status_code=status.HTTP_200_OK,
    responses={
        401: {"description": "Token ausente o inválido"},
        409: {"description": "La empresa o el correo ya están registrados"},
        422: {"description": "Datos de entrada inválidos"}
    }
)
def create_company(
    company_data: CompanyCreate,
    token: str = Depends(verify_token)
):
    del token

    duplicated_name = find_company_by_name(company_data.companyName)

    duplicated_email = next(
        (
            company
            for company in companies
            if company.email.strip().lower()
            == company_data.email.strip().lower()
        ),
        None
    )

    if duplicated_name is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una empresa con ese nombre"
        )

    if duplicated_email is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una empresa con ese correo electrónico"
        )

    company = Company(
        id=str(uuid4()),
        **company_data.model_dump()
    )

    companies.append(company)

    return company


@app.get(
    "/companies",
    tags=["Companies"],
    summary="Listar empresas",
    description="Devuelve todas las empresas registradas.",
    response_model=list[Company],
    responses={
        401: {"description": "Token ausente o inválido"}
    }
)
def list_companies(token: str = Depends(verify_token)):
    del token
    return companies


@app.get(
    "/companies/{company_id}",
    tags=["Companies"],
    summary="Buscar una empresa por ID",
    response_model=Company,
    responses={
        401: {"description": "Token ausente o inválido"},
        404: {"description": "Empresa no encontrada"}
    }
)
def get_company(
    company_id: str,
    token: str = Depends(verify_token)
):
    del token

    company = find_company_by_id(company_id)

    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa no encontrada"
        )

    return company


# ---------------------------------------------------------
# Endpoints de cuentas
# ---------------------------------------------------------

@app.post(
    "/accounts",
    tags=["Accounts"],
    summary="Registrar una cuenta",
    description=(
        "Registra una cuenta vinculada a una empresa existente. "
        "El límite predeterminado es 5000 y el descuento es 5%."
    ),
    response_model=Account,
    status_code=status.HTTP_200_OK,
    responses={
        401: {"description": "Token ausente o inválido"},
        404: {"description": "Empresa asociada no encontrada"},
        422: {"description": "Datos de entrada inválidos"}
    }
)
def create_account(
    account_data: AccountCreate,
    token: str = Depends(verify_token)
):
    del token

    company = find_company_by_id(account_data.companyId)

    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No existe una empresa con el companyId indicado"
        )

    account = Account(
        id=str(uuid4()),
        **account_data.model_dump()
    )

    accounts.append(account)

    return account


@app.get(
    "/accounts",
    tags=["Accounts"],
    summary="Listar cuentas",
    response_model=list[Account],
    responses={
        401: {"description": "Token ausente o inválido"}
    }
)
def list_accounts(token: str = Depends(verify_token)):
    del token
    return accounts


# ---------------------------------------------------------
# Verificación de crédito
# ---------------------------------------------------------

@app.post(
    "/credit-check",
    tags=["Credit Check"],
    summary="Ejecutar una verificación de crédito",
    description=(
        "Calcula una calificación entre 1 y 10, recomienda un límite "
        "de gasto y un descuento, y registra automáticamente el historial."
    ),
    response_model=CreditResponse,
    responses={
        401: {"description": "Token ausente o inválido"},
        404: {"description": "Empresa no encontrada"},
        422: {"description": "Datos de entrada inválidos"}
    }
)
def verify_credit(
    request: CreditRequest,
    token: str = Depends(verify_token)
):
    del token

    company = find_company_by_name(request.companyName)

    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La empresa debe registrarse antes de verificar su crédito"
        )

    score = calculate_credit_score(company.companyName)

    if score >= 8:
        spending_limit = 15000
        discount_percentage = 12
    elif score >= 5:
        spending_limit = 8000
        discount_percentage = 7
    else:
        spending_limit = 3000
        discount_percentage = 2

    history_record = CreditHistory(
        id=str(uuid4()),
        companyName=company.companyName,
        requestDate=get_paraguay_datetime(),
        creditScore=score
    )

    credit_history.append(history_record)

    return CreditResponse(
        companyName=company.companyName,
        creditScore=score,
        recommendedSpendingLimit=spending_limit,
        recommendedDiscountPercentage=discount_percentage
    )


# ---------------------------------------------------------
# Historial de crédito
# ---------------------------------------------------------

@app.get(
    "/credit-history/{company_name}",
    tags=["Credit History"],
    summary="Consultar historial de crédito",
    description=(
        "Devuelve las verificaciones realizadas para una empresa. "
        "La búsqueda no distingue mayúsculas y minúsculas."
    ),
    response_model=list[CreditHistory],
    responses={
        401: {"description": "Token ausente o inválido"},
        404: {"description": "Historial no encontrado"}
    }
)
def get_credit_history(
    company_name: str,
    token: str = Depends(verify_token)
):
    del token

    normalized_name = company_name.strip().lower()

    result = [
        record
        for record in credit_history
        if record.companyName.strip().lower() == normalized_name
    ]

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No existe historial para esta empresa"
        )

    return result