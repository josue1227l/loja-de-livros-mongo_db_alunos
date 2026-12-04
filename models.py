from pymongo import MongoClient, DESCENDING
from bson.objectid import ObjectId
import os

# Configuração da conexão com o MongoDB Atlas
MONGO_URI = os.environ.get("MONGO_URI")

client = None
db = None

try:
    if not MONGO_URI:
        raise ValueError("MONGO_URI não definida")

    client = MongoClient(MONGO_URI)
    client.admin.command("ping")
    db = client.livraria

except Exception as e:
    print(f"Erro ao conectar ao MongoDB: {e}")

# Coleções
livros = db.livros if db is not None else None
usuarios = db.usuarios if db is not None else None
pedidos = db.pedidos if db is not None else None


# Função auxiliar para converter IDs
def converter_objectid(id_entrada):
    try:
        if isinstance(id_entrada, ObjectId):
            return id_entrada

        return ObjectId(str(id_entrada))

    except Exception:
        return None


class Livro:
    def __init__(
        self,
        titulo,
        preco,
        categoria,
        tags,
        autores,
        mais_recente_edicao,
        numero_autores,
        data_publicacao,
        editora,
        descricao,
        isbn,
        estoque,
        imagem_capa,
    ):
        self.titulo = titulo
        self.preco = preco
        self.categoria = categoria
        self.tags = tags
        self.autores = autores
        self.mais_recente_edicao = mais_recente_edicao
        self.numero_autores = numero_autores
        self.data_publicacao = data_publicacao
        self.editora = editora
        self.descricao = descricao
        self.isbn = isbn
        self.estoque = estoque
        self.imagem_capa = imagem_capa

    def salvar(self):
        documento = {
            "titulo": self.titulo,
            "preco": self.preco,
            "categoria": self.categoria,
            "tags": self.tags,
            "autores": self.autores,
            "mais_recente_edicao": self.mais_recente_edicao,
            "numero_autores": self.numero_autores,
            "data_publicacao": self.data_publicacao,
            "editora": self.editora,
            "descricao": self.descricao,
            "isbn": self.isbn,
            "estoque": self.estoque,
            "imagem_capa": self.imagem_capa
        }

        resultado = livros.insert_one(documento)
        return resultado.inserted_id

    @staticmethod
    def buscar_por_id(id_livro):
        oid = converter_objectid(id_livro)

        if oid is None:
            return None

        try:
            return livros.find_one({"_id": oid})
        except Exception as e:
            print(f"Erro ao buscar livro: {e}")
            return None

    @staticmethod
    def buscar_todos():
        return list(livros.find())

    @staticmethod
    def buscar_livros(filtros=None, pagina=1, por_pagina=12):
        filtros = filtros or {}

        pagina = max(int(pagina), 1)
        por_pagina = max(int(por_pagina), 1)

        skip = (pagina - 1) * por_pagina

        total = livros.count_documents(filtros)

        resultado = list(
            livros.find(filtros)
            .sort("titulo", 1)
            .skip(skip)
            .limit(por_pagina)
        )

        return resultado, total

    @staticmethod
    def categorias_disponiveis():
        return livros.distinct("categoria")

    @staticmethod
    def tags_disponiveis():
        pipeline = [
            {"$unwind": "$tags"},
            {"$group": {"_id": "$tags"}},
            {"$sort": {"_id": 1}}
        ]

        resultado = livros.aggregate(pipeline)

        return [item["_id"] for item in resultado]


class Usuario:
    def __init__(self, nome, email, senha):
        self.nome = nome
        self.email = email
        self.senha = senha

    def salvar(self):
        import bcrypt

        senha_hash = bcrypt.hashpw(
            self.senha.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        documento = {
            "nome": self.nome,
            "email": self.email,
            "senha": senha_hash
        }

        resultado = usuarios.insert_one(documento)
        return resultado.inserted_id

    @staticmethod
    def buscar_por_email(email):
        return usuarios.find_one({"email": email})

    @staticmethod
    def buscar_por_id(id_usuario):
        oid = converter_objectid(id_usuario)

        if oid is None:
            return None

        try:
            return usuarios.find_one({"_id": oid})
        except Exception as e:
            print(f"Erro ao buscar usuário: {e}")
            return None


class Pedido:
    def __init__(self, id_usuario, livros, data, total, status="pendente"):
        self.id_usuario = id_usuario
        self.livros = livros
        self.data = data
        self.total = total
        self.status = status

    def salvar(self):
        id_usuario = converter_objectid(self.id_usuario)

        if id_usuario is None:
            raise ValueError("ID de usuário inválido")

        documento = {
            "id_usuario": id_usuario,
            "livros": self.livros,
            "data": self.data,
            "total": self.total,
            "status": self.status
        }

        resultado = pedidos.insert_one(documento)
        return resultado.inserted_id

    @staticmethod
    def buscar_por_usuario(id_usuario):
        oid = converter_objectid(id_usuario)

        if oid is None:
            return []

        return list(
            pedidos.find({"id_usuario": oid}).sort("data", DESCENDING)
        )

    @staticmethod
    def buscar_por_id(id_pedido):
        oid = converter_objectid(id_pedido)

        if oid is None:
            return None

        try:
            return pedidos.find_one({"_id": oid})
        except Exception as e:
            print(f"Erro ao buscar pedido: {e}")
            return None