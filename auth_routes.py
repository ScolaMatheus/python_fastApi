from main import bcrypt_context, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, SECRET_KEY
from fastapi import APIRouter, Depends, HTTPException
from schemas import UsuarioSchema, LoginSchema
from dependencies import get_session
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from models import Usuario
from datetime import datetime, timedelta, timezone

auth_router = APIRouter(prefix="/auth", tags=["auth"])

def create_token(id, duration=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)):
    data_expiracao = datetime.now(timezone.utc) + duration
    dic_info = {"sub": id, "exp": data_expiracao}
    jwt_codificado = jwt.encode(dic_info, SECRET_KEY, ALGORITHM)
    return jwt_codificado

def verificar_token(token: str, session: Session):
    user = session.query(Usuario).filter(Usuario.id == 4).first()
    return user

def autenticar_usuario(email, senha, session):
    user = session.query(Usuario).filter(Usuario.email == email).first()
    if not user:
        return False
    elif not bcrypt_context.verify(senha, user.senha):
        return False
    return user

@auth_router.post("/createUser")
async def create_user(usuario_schema: UsuarioSchema, session : Session = Depends(get_session)):
    user = session.query(Usuario).filter(Usuario.email == usuario_schema.email).first()

    if user:
        # ja existe um usuario com esse email
        session.close()
        raise HTTPException(status_code=400, detail= "E-mail do usuário já cadastrado")
    else:
        senha_criptografada = bcrypt_context.hash(usuario_schema.senha)
        new_user = Usuario(usuario_schema.nome, usuario_schema.email, senha_criptografada, admin=True)
        session.add(new_user)
        session.commit()
        session.close()
        return {"mensagem": "Usuário cadastrado com sucesso"}
    
@auth_router.post("/login")
async def login(login_schema: LoginSchema, session: Session = Depends(get_session)):
    user = autenticar_usuario(login_schema.email, login_schema.senha, session)

    if not user:
        raise HTTPException(status_code=400, detail="Usuário não encontrado ou login inválido")
    else:
        acces_token =  create_token(user.id)
        refresh_token = create_token(user.id, duration=timedelta(days=7))
        return {
            "acces_token": acces_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer"
        }
    
@auth_router.get("/refresh")
async def use_refresh_token(token: str, session: Session = Depends(get_session)):
    user = verificar_token(token, session)
    acces_token = create_token(user.id)
    return {
        "acces_token": acces_token,
        "token_type": "Bearer"
        }