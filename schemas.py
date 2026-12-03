from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SchemaBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UsuarioCreate(SchemaBase):
    matricula: str
    nome: str
    email: str
    departamento: str
    cargo: str


class UsuarioRead(SchemaBase):
    id: int
    matricula: str
    nome: str
    email: str
    departamento: str
    cargo: str


class UsuarioRhCreate(SchemaBase):
    funcionario_id: int
    nivel_acesso: str
    ativo: bool = True


class UsuarioRhRead(SchemaBase):
    id: int
    funcionario_id: int
    nivel_acesso: str
    ativo: bool


class DenunciaCreate(SchemaBase):
    titulo: str
    descricao: str
    status: str = "aberta"
    gravidade: str


class DenunciaUpdate(SchemaBase):
    status: str
    gravidade: str


class DenunciaRead(SchemaBase):
    id: int
    codigo_anonimo: str
    titulo: str
    descricao: str
    data_criacao: datetime
    status: str
    gravidade: str


class ComentarioCreate(SchemaBase):
    denuncia_id: int
    usuario_rh_id: int
    texto: str
    visivel_denunciante: bool = False


class ComentarioRead(SchemaBase):
    id: int
    denuncia_id: int
    usuario_rh_id: int
    texto: str
    data_comentario: datetime
    visivel_denunciante: bool
