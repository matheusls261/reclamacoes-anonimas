from datetime import datetime, timezone

from sqlmodel import Field, Relationship, SQLModel


class Usuario(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    matricula: str = Field(index=True, unique=True)
    nome: str
    email: str = Field(index=True, unique=True)
    departamento: str
    cargo: str

    usuarios_rh: list["UsuarioRh"] = Relationship(back_populates="funcionario")


class UsuarioRh(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    funcionario_id: int = Field(foreign_key="usuario.id", index=True)
    nivel_acesso: str
    ativo: bool = True

    funcionario: Usuario = Relationship(back_populates="usuarios_rh")
    comentarios: list["Comentario"] = Relationship(back_populates="usuario_rh")


class Denuncia(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    codigo_anonimo: str = Field(index=True, unique=True)
    titulo: str
    descricao: str
    data_criacao: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "aberta"
    gravidade: str

    comentarios: list["Comentario"] = Relationship(back_populates="denuncia")


class Comentario(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    denuncia_id: int = Field(foreign_key="denuncia.id", index=True)
    usuario_rh_id: int = Field(foreign_key="usuariorh.id", index=True)
    texto: str
    data_comentario: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    visivel_denunciante: bool = False

    denuncia: Denuncia = Relationship(back_populates="comentarios")
    usuario_rh: UsuarioRh = Relationship(back_populates="comentarios")