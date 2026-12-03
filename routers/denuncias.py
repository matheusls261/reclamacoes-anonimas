from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from database import get_session
from models import Denuncia
from schemas import DenunciaCreate, DenunciaRead, DenunciaUpdate

router = APIRouter(prefix="/denuncias", tags=["Denúncias"])

SessionDep = Annotated[Session, Depends(get_session)]


def gerar_codigo_anonimo(session: Session) -> str:
    codigo = uuid4().hex[:12]
    while session.exec(
        select(Denuncia.id).where(Denuncia.codigo_anonimo == codigo)
    ).first() is not None:
        codigo = uuid4().hex[:12]
    return codigo


@router.post("/", response_model=DenunciaRead, status_code=status.HTTP_201_CREATED)
def criar_denuncia(
    denuncia_data: DenunciaCreate,
    session: SessionDep,
) -> Denuncia:
    denuncia = Denuncia(
        codigo_anonimo=gerar_codigo_anonimo(session),
        **denuncia_data.model_dump(),
    )
    session.add(denuncia)
    session.commit()
    session.refresh(denuncia)
    return denuncia


@router.get("/", response_model=list[DenunciaRead])
def listar_denuncias(session: SessionDep) -> list[Denuncia]:
    return list(session.exec(select(Denuncia)).all())


@router.get("/{denuncia_id}", response_model=DenunciaRead)
def buscar_denuncia(denuncia_id: int, session: SessionDep) -> Denuncia:
    denuncia = session.get(Denuncia, denuncia_id)
    if denuncia is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Denúncia não encontrada",
        )
    return denuncia


@router.put("/{denuncia_id}", response_model=DenunciaRead)
def atualizar_denuncia(
    denuncia_id: int,
    denuncia_data: DenunciaUpdate,
    session: SessionDep,
) -> Denuncia:
    denuncia = session.get(Denuncia, denuncia_id)
    if denuncia is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Denúncia não encontrada",
        )

    denuncia.status = denuncia_data.status
    denuncia.gravidade = denuncia_data.gravidade
    session.add(denuncia)
    session.commit()
    session.refresh(denuncia)
    return denuncia


@router.delete("/{denuncia_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_denuncia(denuncia_id: int, session: SessionDep) -> Response:
    denuncia = session.get(Denuncia, denuncia_id)
    if denuncia is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Denúncia não encontrada",
        )

    try:
        session.delete(denuncia)
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O registro não pode ser excluído por possuir vínculos ativos",
        ) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
