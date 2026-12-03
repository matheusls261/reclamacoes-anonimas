from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from database import get_session
from models import Comentario, Denuncia, UsuarioRh
from schemas import ComentarioCreate, ComentarioRead

router = APIRouter(prefix="/comentarios", tags=["Comentários"])

SessionDep = Annotated[Session, Depends(get_session)]


def validar_relacionamentos(
    denuncia_id: int,
    usuario_rh_id: int,
    session: Session,
) -> None:
    if session.get(Denuncia, denuncia_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Denúncia não encontrada",
        )
    if session.get(UsuarioRh, usuario_rh_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário RH não encontrado",
        )


@router.post("/", response_model=ComentarioRead, status_code=status.HTTP_201_CREATED)
def criar_comentario(
    comentario_data: ComentarioCreate,
    session: SessionDep,
) -> Comentario:
    validar_relacionamentos(
        comentario_data.denuncia_id,
        comentario_data.usuario_rh_id,
        session,
    )
    comentario = Comentario(**comentario_data.model_dump())
    session.add(comentario)
    session.commit()
    session.refresh(comentario)
    return comentario


@router.get("/", response_model=list[ComentarioRead])
def listar_comentarios(session: SessionDep) -> list[Comentario]:
    return list(session.exec(select(Comentario)).all())


@router.get("/{comentario_id}", response_model=ComentarioRead)
def buscar_comentario(comentario_id: int, session: SessionDep) -> Comentario:
    comentario = session.get(Comentario, comentario_id)
    if comentario is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comentário não encontrado",
        )
    return comentario


@router.put("/{comentario_id}", response_model=ComentarioRead)
def atualizar_comentario(
    comentario_id: int,
    comentario_data: ComentarioCreate,
    session: SessionDep,
) -> Comentario:
    comentario = session.get(Comentario, comentario_id)
    if comentario is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comentário não encontrado",
        )

    validar_relacionamentos(
        comentario_data.denuncia_id,
        comentario_data.usuario_rh_id,
        session,
    )
    comentario.denuncia_id = comentario_data.denuncia_id
    comentario.usuario_rh_id = comentario_data.usuario_rh_id
    comentario.texto = comentario_data.texto
    comentario.visivel_denunciante = comentario_data.visivel_denunciante
    session.add(comentario)
    session.commit()
    session.refresh(comentario)
    return comentario


@router.delete("/{comentario_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_comentario(comentario_id: int, session: SessionDep) -> Response:
    comentario = session.get(Comentario, comentario_id)
    if comentario is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comentário não encontrado",
        )

    try:
        session.delete(comentario)
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O registro não pode ser excluído por possuir vínculos ativos",
        ) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
