from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from collections import defaultdict


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class Produto(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    nome: str
    preco: float
    categoria: str
    data_criacao: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProdutoCreate(BaseModel):
    nome: str
    preco: float
    categoria: str

class ProdutoUpdate(BaseModel):
    nome: Optional[str] = None
    preco: Optional[float] = None
    categoria: Optional[str] = None

class Venda(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    produto_id: str
    produto_nome: str
    quantidade: int
    valor_total: float
    data_venda: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class VendaCreate(BaseModel):
    produto_id: str
    quantidade: int

class HistoricoMes(BaseModel):
    mes: str
    ano: int
    produtos: List[Produto]
    total_produtos: int

class MediaVenda(BaseModel):
    produto_id: str
    produto_nome: str
    categoria: str
    total_vendas: int
    total_valor: float
    media_mensal: float
    media_por_venda: float

class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str


# Helper function to prepare datetime for MongoDB
def prepare_for_mongo(data):
    if isinstance(data, dict):
        result = {}
        for key, value in data.items():
            if isinstance(value, datetime):
                result[key] = value.isoformat()
            else:
                result[key] = value
        return result
    return data

def parse_from_mongo(item):
    if isinstance(item, dict):
        result = {}
        for key, value in item.items():
            if key.endswith('_criacao') or key.endswith('_venda') or key == 'timestamp':
                if isinstance(value, str):
                    try:
                        result[key] = datetime.fromisoformat(value)
                    except:
                        result[key] = value
                else:
                    result[key] = value
            else:
                result[key] = value
        return result
    return item


# PRODUTOS ENDPOINTS
@api_router.post("/produtos", response_model=Produto)
async def criar_produto(produto: ProdutoCreate):
    try:
        produto_obj = Produto(**produto.dict())
        produto_dict = prepare_for_mongo(produto_obj.dict())
        await db.produtos.insert_one(produto_dict)
        return produto_obj
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/produtos", response_model=List[Produto])
async def listar_produtos():
    try:
        produtos = await db.produtos.find().to_list(1000)
        return [Produto(**parse_from_mongo(produto)) for produto in produtos]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/produtos/{produto_id}", response_model=Produto)
async def obter_produto(produto_id: str):
    try:
        produto = await db.produtos.find_one({"id": produto_id})
        if not produto:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        return Produto(**parse_from_mongo(produto))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.put("/produtos/{produto_id}", response_model=Produto)
async def atualizar_produto(produto_id: str, produto_update: ProdutoUpdate):
    try:
        produto = await db.produtos.find_one({"id": produto_id})
        if not produto:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        
        update_data = {}
        if produto_update.nome is not None:
            update_data["nome"] = produto_update.nome
        if produto_update.preco is not None:
            update_data["preco"] = produto_update.preco
        if produto_update.categoria is not None:
            update_data["categoria"] = produto_update.categoria
            
        if update_data:
            await db.produtos.update_one({"id": produto_id}, {"$set": update_data})
            
        produto_atualizado = await db.produtos.find_one({"id": produto_id})
        return Produto(**parse_from_mongo(produto_atualizado))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.delete("/produtos/{produto_id}")
async def deletar_produto(produto_id: str):
    try:
        resultado = await db.produtos.delete_one({"id": produto_id})
        if resultado.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        return {"message": "Produto deletado com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# VENDAS ENDPOINTS
@api_router.post("/vendas", response_model=Venda)
async def criar_venda(venda: VendaCreate):
    try:
        # Buscar o produto
        produto = await db.produtos.find_one({"id": venda.produto_id})
        if not produto:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        
        valor_total = produto["preco"] * venda.quantidade
        
        venda_obj = Venda(
            produto_id=venda.produto_id,
            produto_nome=produto["nome"],
            quantidade=venda.quantidade,
            valor_total=valor_total
        )
        
        venda_dict = prepare_for_mongo(venda_obj.dict())
        await db.vendas.insert_one(venda_dict)
        return venda_obj
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/vendas", response_model=List[Venda])
async def listar_vendas():
    try:
        vendas = await db.vendas.find().to_list(1000)
        return [Venda(**parse_from_mongo(venda)) for venda in vendas]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# HISTÓRICO ENDPOINTS
@api_router.get("/historico", response_model=List[HistoricoMes])
async def obter_historico():
    try:
        produtos = await db.produtos.find().to_list(1000)
        produtos_parsed = [Produto(**parse_from_mongo(produto)) for produto in produtos]
        
        # Agrupar por mês/ano
        historico_dict = defaultdict(list)
        
        for produto in produtos_parsed:
            # Extrair mês e ano da data de criação
            mes_ano = f"{produto.data_criacao.year}-{produto.data_criacao.month:02d}"
            historico_dict[mes_ano].append(produto)
        
        # Converter para lista de HistoricoMes
        historico = []
        for mes_ano, produtos_mes in historico_dict.items():
            ano, mes = mes_ano.split('-')
            mes_nome = {
                '01': 'Janeiro', '02': 'Fevereiro', '03': 'Março',
                '04': 'Abril', '05': 'Maio', '06': 'Junho',
                '07': 'Julho', '08': 'Agosto', '09': 'Setembro',
                '10': 'Outubro', '11': 'Novembro', '12': 'Dezembro'
            }[mes]
            
            historico.append(HistoricoMes(
                mes=mes_nome,
                ano=int(ano),
                produtos=produtos_mes,
                total_produtos=len(produtos_mes)
            ))
        
        # Ordenar por ano e mês (mais recente primeiro)
        historico.sort(key=lambda x: (x.ano, list({
            'Janeiro': 1, 'Fevereiro': 2, 'Março': 3,
            'Abril': 4, 'Maio': 5, 'Junho': 6,
            'Julho': 7, 'Agosto': 8, 'Setembro': 9,
            'Outubro': 10, 'Novembro': 11, 'Dezembro': 12
        }.keys()).index(x.mes) + 1), reverse=True)
        
        return historico
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# HISTÓRICO DE VENDAS POR MÊS
class HistoricoVendasMes(BaseModel):
    mes: str
    ano: int
    vendas: List[Venda]
    total_vendas: int
    valor_total_mes: float

@api_router.get("/historico-vendas", response_model=List[HistoricoVendasMes])
async def obter_historico_vendas():
    try:
        vendas = await db.vendas.find().to_list(1000)
        vendas_parsed = [Venda(**parse_from_mongo(venda)) for venda in vendas]
        
        # Agrupar vendas por mês/ano
        historico_vendas_dict = defaultdict(list)
        
        for venda in vendas_parsed:
            # Extrair mês e ano da data de venda
            mes_ano = f"{venda.data_venda.year}-{venda.data_venda.month:02d}"
            historico_vendas_dict[mes_ano].append(venda)
        
        # Converter para lista de HistoricoVendasMes
        historico_vendas = []
        for mes_ano, vendas_mes in historico_vendas_dict.items():
            ano, mes = mes_ano.split('-')
            mes_nome = {
                '01': 'Janeiro', '02': 'Fevereiro', '03': 'Março',
                '04': 'Abril', '05': 'Maio', '06': 'Junho',
                '07': 'Julho', '08': 'Agosto', '09': 'Setembro',
                '10': 'Outubro', '11': 'Novembro', '12': 'Dezembro'
            }[mes]
            
            valor_total_mes = sum(venda.valor_total for venda in vendas_mes)
            
            historico_vendas.append(HistoricoVendasMes(
                mes=mes_nome,
                ano=int(ano),
                vendas=vendas_mes,
                total_vendas=len(vendas_mes),
                valor_total_mes=valor_total_mes
            ))
        
        # Ordenar por ano e mês (mais recente primeiro)
        historico_vendas.sort(key=lambda x: (x.ano, list({
            'Janeiro': 1, 'Fevereiro': 2, 'Março': 3,
            'Abril': 4, 'Maio': 5, 'Junho': 6,
            'Julho': 7, 'Agosto': 8, 'Setembro': 9,
            'Outubro': 10, 'Novembro': 11, 'Dezembro': 12
        }.keys()).index(x.mes) + 1), reverse=True)
        
        return historico_vendas
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# FILTROS DE MÊS/ANO
@api_router.get("/meses-disponiveis")
async def obter_meses_disponiveis():
    try:
        # Obter meses de produtos
        produtos = await db.produtos.find().to_list(1000)
        vendas = await db.vendas.find().to_list(1000)
        
        meses_produtos = set()
        meses_vendas = set()
        
        for produto in produtos:
            produto_parsed = parse_from_mongo(produto)
            data = produto_parsed.get('data_criacao')
            if isinstance(data, str):
                data = datetime.fromisoformat(data)
            if data:
                mes_ano = f"{data.year}-{data.month:02d}"
                meses_produtos.add(mes_ano)
        
        for venda in vendas:
            venda_parsed = parse_from_mongo(venda)
            data = venda_parsed.get('data_venda')
            if isinstance(data, str):
                data = datetime.fromisoformat(data)
            if data:
                mes_ano = f"{data.year}-{data.month:02d}"
                meses_vendas.add(mes_ano)
        
        # Converter para formato legível
        meses_nomes = {
            '01': 'Janeiro', '02': 'Fevereiro', '03': 'Março',
            '04': 'Abril', '05': 'Maio', '06': 'Junho',
            '07': 'Julho', '08': 'Agosto', '09': 'Setembro',
            '10': 'Outubro', '11': 'Novembro', '12': 'Dezembro'
        }
        
        meses_formatados_produtos = []
        for mes_ano in sorted(meses_produtos, reverse=True):
            ano, mes = mes_ano.split('-')
            meses_formatados_produtos.append({
                "mes_ano": mes_ano,
                "nome": f"{meses_nomes[mes]} {ano}",
                "ano": int(ano),
                "mes_num": int(mes)
            })
        
        meses_formatados_vendas = []
        for mes_ano in sorted(meses_vendas, reverse=True):
            ano, mes = mes_ano.split('-')
            meses_formatados_vendas.append({
                "mes_ano": mes_ano,
                "nome": f"{meses_nomes[mes]} {ano}",
                "ano": int(ano),
                "mes_num": int(mes)
            })
        
        return {
            "meses_produtos": meses_formatados_produtos,
            "meses_vendas": meses_formatados_vendas
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# MÉDIAS ENDPOINTS
@api_router.get("/medias", response_model=List[MediaVenda])
async def obter_medias_vendas():
    try:
        vendas = await db.vendas.find().to_list(1000)
        produtos = await db.produtos.find().to_list(1000)
        
        vendas_parsed = [Venda(**parse_from_mongo(venda)) for venda in vendas]
        produtos_dict = {produto["id"]: produto for produto in produtos}
        
        # Agrupar vendas por produto
        vendas_por_produto = defaultdict(list)
        for venda in vendas_parsed:
            vendas_por_produto[venda.produto_id].append(venda)
        
        medias = []
        for produto_id, vendas_produto in vendas_por_produto.items():
            if produto_id not in produtos_dict:
                continue
                
            produto = produtos_dict[produto_id]
            total_vendas = len(vendas_produto)
            total_valor = sum(venda.valor_total for venda in vendas_produto)
            
            # Calcular média mensal (assumindo que temos vendas de pelo menos 1 mês)
            meses_unicos = set()
            for venda in vendas_produto:
                mes_ano = f"{venda.data_venda.year}-{venda.data_venda.month:02d}"
                meses_unicos.add(mes_ano)
            
            num_meses = len(meses_unicos) if meses_unicos else 1
            media_mensal = total_vendas / num_meses
            media_por_venda = total_valor / total_vendas if total_vendas > 0 else 0
            
            medias.append(MediaVenda(
                produto_id=produto_id,
                produto_nome=produto["nome"],
                categoria=produto["categoria"],
                total_vendas=total_vendas,
                total_valor=total_valor,
                media_mensal=media_mensal,
                media_por_venda=media_por_venda
            ))
        
        # Ordenar por total de vendas (decrescente)
        medias.sort(key=lambda x: x.total_vendas, reverse=True)
        return medias
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# DASHBOARD ENDPOINTS
@api_router.get("/dashboard")
async def obter_dashboard():
    try:
        total_produtos = await db.produtos.count_documents({})
        total_vendas = await db.vendas.count_documents({})
        
        # Valor total das vendas
        vendas = await db.vendas.find().to_list(1000)
        valor_total_vendas = sum(venda.get("valor_total", 0) for venda in vendas)
        
        # Produtos por categoria
        produtos = await db.produtos.find().to_list(1000)
        categorias = defaultdict(int)
        for produto in produtos:
            categorias[produto.get("categoria", "Sem categoria")] += 1
        
        return {
            "total_produtos": total_produtos,
            "total_vendas": total_vendas,
            "valor_total_vendas": valor_total_vendas,
            "categorias": dict(categorias)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# STATUS CHECK ENDPOINTS (mantendo compatibilidade)
@api_router.get("/")
async def root():
    return {"message": "Sistema de Gerenciamento de Estoque"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    status_dict = prepare_for_mongo(status_obj.dict())
    await db.status_checks.insert_one(status_dict)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**parse_from_mongo(status_check)) for status_check in status_checks]


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()