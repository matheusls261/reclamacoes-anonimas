from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from database import get_session
from models import Usuario, UsuarioRh
from schemas import UsuarioRhCreate, UsuarioRhRead

router = APIRouter(prefix="/usuarios-rh", tags=["Usuários RH"])

SessionDep = Annotated[Session, Depends(get_session)]


def validar_funcionario(funcionario_id: int, session: Session) -> None:
    if session.get(Usuario, funcionario_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Funcionário não encontrado",
        )


@router.post("/", response_model=UsuarioRhRead, status_code=status.HTTP_201_CREATED)
def criar_usuario_rh(
    usuario_rh_data: UsuarioRhCreate,
    session: SessionDep,
) -> UsuarioRh:
    validar_funcionario(usuario_rh_data.funcionario_id, session)
    usuario_rh = UsuarioRh(**usuario_rh_data.model_dump())
    session.add(usuario_rh)
    session.commit()
    session.refresh(usuario_rh)
    return usuario_rh


@router.get("/", response_model=list[UsuarioRhRead])
def listar_usuarios_rh(session: SessionDep) -> list[UsuarioRh]:
    return list(session.exec(select(UsuarioRh)).all())


@router.get("/{usuario_rh_id}", response_model=UsuarioRhRead)
def buscar_usuario_rh(usuario_rh_id: int, session: SessionDep) -> UsuarioRh:
    usuario_rh = session.get(UsuarioRh, usuario_rh_id)
    if usuario_rh is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário RH não encontrado",
        )
    return usuario_rh


@router.put("/{usuario_rh_id}", response_model=UsuarioRhRead)
def atualizar_usuario_rh(
    usuario_rh_id: int,
    usuario_rh_data: UsuarioRhCreate,
    session: SessionDep,
) -> UsuarioRh:
    usuario_rh = session.get(UsuarioRh, usuario_rh_id)
    if usuario_rh is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário RH não encontrado",
        )

    validar_funcionario(usuario_rh_data.funcionario_id, session)
    usuario_rh.funcionario_id = usuario_rh_data.funcionario_id
    usuario_rh.nivel_acesso = usuario_rh_data.nivel_acesso
    usuario_rh.ativo = usuario_rh_data.ativo
    session.add(usuario_rh)
    session.commit()
    session.refresh(usuario_rh)
    return usuario_rh


@router.delete("/{usuario_rh_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_usuario_rh(usuario_rh_id: int, session: SessionDep) -> Response:
    usuario_rh = session.get(UsuarioRh, usuario_rh_id)
    if usuario_rh is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário RH não encontrado",
        )

    try:
        session.delete(usuario_rh)
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O registro não pode ser excluído por possuir vínculos ativos",
        ) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
