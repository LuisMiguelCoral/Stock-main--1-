import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Configuração do axios
const api = axios.create({
  baseURL: API,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Componente Dashboard
const Dashboard = ({ onNavigate }) => {
  const [dashboardData, setDashboardData] = useState({
    total_produtos: 0,
    total_vendas: 0,
    valor_total_vendas: 0,
    categorias: {}
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await api.get('/dashboard');
      setDashboardData(response.data);
    } catch (error) {
      console.error('Erro ao buscar dados do dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-gray-800">Dashboard</h1>
      
      {/* Cards de Resumo */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-gradient-to-r from-blue-500 to-blue-600 text-white p-6 rounded-lg shadow-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-blue-100">Total de Produtos</p>
              <p className="text-3xl font-bold">{dashboardData.total_produtos}</p>
            </div>
            <div className="text-4xl opacity-80">📦</div>
          </div>
        </div>

        <div className="bg-gradient-to-r from-green-500 to-green-600 text-white p-6 rounded-lg shadow-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-green-100">Total de Vendas</p>
              <p className="text-3xl font-bold">{dashboardData.total_vendas}</p>
            </div>
            <div className="text-4xl opacity-80">🛍️</div>
          </div>
        </div>

        <div className="bg-gradient-to-r from-purple-500 to-purple-600 text-white p-6 rounded-lg shadow-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-purple-100">Valor Total</p>
              <p className="text-3xl font-bold">R$ {dashboardData.valor_total_vendas.toFixed(2)}</p>
            </div>
            <div className="text-4xl opacity-80">💰</div>
          </div>
        </div>

        <div className="bg-gradient-to-r from-orange-500 to-orange-600 text-white p-6 rounded-lg shadow-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-orange-100">Categorias</p>
              <p className="text-3xl font-bold">{Object.keys(dashboardData.categorias).length}</p>
            </div>
            <div className="text-4xl opacity-80">🏷️</div>
          </div>
        </div>
      </div>

      {/* Categorias */}
      {Object.keys(dashboardData.categorias).length > 0 && (
        <div className="bg-white p-6 rounded-lg shadow-lg">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">Produtos por Categoria</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {Object.entries(dashboardData.categorias).map(([categoria, quantidade]) => (
              <div key={categoria} className="bg-gray-50 p-4 rounded-lg text-center">
                <p className="text-sm text-gray-600">{categoria}</p>
                <p className="text-2xl font-bold text-gray-800">{quantidade}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Ações Rápidas */}
      <div className="bg-white p-6 rounded-lg shadow-lg">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">Ações Rápidas</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <button
            onClick={() => onNavigate('produtos')}
            className="bg-blue-500 hover:bg-blue-600 text-white p-4 rounded-lg transition-colors"
          >
            <div className="text-2xl mb-2">📦</div>
            <div>Gerenciar Produtos</div>
          </button>
          <button
            onClick={() => onNavigate('historico')}
            className="bg-green-500 hover:bg-green-600 text-white p-4 rounded-lg transition-colors"
          >
            <div className="text-2xl mb-2">📅</div>
            <div>Ver Histórico</div>
          </button>
          <button
            onClick={() => onNavigate('medias')}
            className="bg-purple-500 hover:bg-purple-600 text-white p-4 rounded-lg transition-colors"
          >
            <div className="text-2xl mb-2">📊</div>
            <div>Médias de Vendas</div>
          </button>
        </div>
      </div>
    </div>
  );
};

// Componente Produtos
const Produtos = () => {
  const [produtos, setProdutos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingProduto, setEditingProduto] = useState(null);
  const [formData, setFormData] = useState({
    nome: '',
    preco: '',
    categoria: ''
  });

  useEffect(() => {
    fetchProdutos();
  }, []);

  const fetchProdutos = async () => {
    try {
      const response = await api.get('/produtos');
      setProdutos(response.data);
    } catch (error) {
      console.error('Erro ao buscar produtos:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingProduto) {
        await api.put(`/produtos/${editingProduto.id}`, formData);
      } else {
        await api.post('/produtos', formData);
      }
      
      setShowModal(false);
      setEditingProduto(null);
      setFormData({ nome: '', preco: '', categoria: '' });
      fetchProdutos();
    } catch (error) {
      console.error('Erro ao salvar produto:', error);
    }
  };

  const handleEdit = (produto) => {
    setEditingProduto(produto);
    setFormData({
      nome: produto.nome,
      preco: produto.preco.toString(),
      categoria: produto.categoria
    });
    setShowModal(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('Tem certeza que deseja deletar este produto?')) {
      try {
        await api.delete(`/produtos/${id}`);
        fetchProdutos();
      } catch (error) {
        console.error('Erro ao deletar produto:', error);
      }
    }
  };

  const openModal = () => {
    setEditingProduto(null);
    setFormData({ nome: '', preco: '', categoria: '' });
    setShowModal(true);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-800">Produtos</h1>
        <button
          onClick={openModal}
          className="bg-blue-500 hover:bg-blue-600 text-white px-6 py-2 rounded-lg transition-colors"
        >
          Novo Produto
        </button>
      </div>

      {/* Tabela de Produtos */}
      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Nome</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Preço</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Categoria</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Data Criação</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Ações</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {produtos.map((produto) => (
                <tr key={produto.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{produto.nome}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">R$ {produto.preco.toFixed(2)}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{produto.categoria}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {new Date(produto.data_criacao).toLocaleDateString('pt-BR')}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500 space-x-2">
                    <button
                      onClick={() => handleEdit(produto)}
                      className="text-blue-600 hover:text-blue-800"
                    >
                      Editar
                    </button>
                    <button
                      onClick={() => handleDelete(produto.id)}
                      className="text-red-600 hover:text-red-800"
                    >
                      Deletar
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white p-6 rounded-lg w-full max-w-md">
            <h2 className="text-xl font-semibold mb-4">
              {editingProduto ? 'Editar Produto' : 'Novo Produto'}
            </h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">Nome</label>
                <input
                  type="text"
                  value={formData.nome}
                  onChange={(e) => setFormData({ ...formData, nome: e.target.value })}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Preço</label>
                <input
                  type="number"
                  step="0.01"
                  value={formData.preco}
                  onChange={(e) => setFormData({ ...formData, preco: e.target.value })}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Categoria</label>
                <input
                  type="text"
                  value={formData.categoria}
                  onChange={(e) => setFormData({ ...formData, categoria: e.target.value })}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                  required
                />
              </div>
              <div className="flex justify-end space-x-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 text-gray-600 border border-gray-300 rounded-md hover:bg-gray-50"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600"
                >
                  {editingProduto ? 'Atualizar' : 'Criar'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

// Componente Histórico
const Historico = () => {
  const [historico, setHistorico] = useState([]);
  const [historicoVendas, setHistoricoVendas] = useState([]);
  const [mesesDisponiveis, setMesesDisponiveis] = useState({meses_produtos: [], meses_vendas: []});
  const [tipoHistorico, setTipoHistorico] = useState('produtos'); // 'produtos' ou 'vendas'
  const [mesSelected, setMesSelected] = useState('todos');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAllData();
  }, []);

  const fetchAllData = async () => {
    try {
      const [historicoRes, historicoVendasRes, mesesRes] = await Promise.all([
        api.get('/historico'),
        api.get('/historico-vendas'),
        api.get('/meses-disponiveis')
      ]);
      
      setHistorico(historicoRes.data);
      setHistoricoVendas(historicoVendasRes.data);
      setMesesDisponiveis(mesesRes.data);
    } catch (error) {
      console.error('Erro ao buscar dados do histórico:', error);
    } finally {
      setLoading(false);
    }
  };

  const getDadosFiltrados = () => {
    const dados = tipoHistorico === 'produtos' ? historico : historicoVendas;
    
    if (mesSelected === 'todos') {
      return dados;
    }
    
    const [ano, mes] = mesSelected.split('-');
    const mesNome = {
      '01': 'Janeiro', '02': 'Fevereiro', '03': 'Março',
      '04': 'Abril', '05': 'Maio', '06': 'Junho',
      '07': 'Julho', '08': 'Agosto', '09': 'Setembro',
      '10': 'Outubro', '11': 'Novembro', '12': 'Dezembro'
    }[mes];
    
    return dados.filter(item => item.mes === mesNome && item.ano === parseInt(ano));
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  const dadosFiltrados = getDadosFiltrados();

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-800">Histórico</h1>
      </div>

      {/* Filtros */}
      <div className="bg-white p-6 rounded-lg shadow-lg">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Tipo de Histórico</label>
            <select
              value={tipoHistorico}
              onChange={(e) => {
                setTipoHistorico(e.target.value);
                setMesSelected('todos');
              }}
              className="w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
            >
              <option value="produtos">📦 Histórico de Produtos</option>
              <option value="vendas">💰 Histórico de Vendas</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Filtrar por Mês</label>
            <select
              value={mesSelected}
              onChange={(e) => setMesSelected(e.target.value)}
              className="w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
            >
              <option value="todos">Todos os Meses</option>
              {(tipoHistorico === 'produtos' ? mesesDisponiveis.meses_produtos : mesesDisponiveis.meses_vendas).map((mes) => (
                <option key={mes.mes_ano} value={mes.mes_ano}>
                  {mes.nome}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Conteúdo do Histórico */}
      {dadosFiltrados.length === 0 ? (
        <div className="bg-white p-8 rounded-lg shadow-lg text-center">
          <p className="text-gray-500">
            {tipoHistorico === 'produtos' ? 'Nenhum produto cadastrado' : 'Nenhuma venda registrada'} 
            {mesSelected !== 'todos' ? ' no período selecionado.' : ' ainda.'}
          </p>
        </div>
      ) : (
        <div className="space-y-6">
          {dadosFiltrados.map((mes, index) => (
            <div key={index} className="bg-white rounded-lg shadow-lg overflow-hidden">
              <div className="bg-gray-50 px-6 py-4 border-b">
                <h2 className="text-xl font-semibold text-gray-800">
                  {mes.mes} {mes.ano} (
                    {tipoHistorico === 'produtos' 
                      ? `${mes.total_produtos} produtos` 
                      : `${mes.total_vendas} vendas - R$ ${mes.valor_total_mes?.toFixed(2) || '0.00'}`
                    })
                </h2>
              </div>
              <div className="p-6">
                {tipoHistorico === 'produtos' ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {mes.produtos.map((produto) => (
                      <div key={produto.id} className="border border-gray-200 rounded-lg p-4">
                        <h3 className="font-medium text-gray-900">{produto.nome}</h3>
                        <p className="text-sm text-gray-500">Categoria: {produto.categoria}</p>
                        <p className="text-sm text-gray-500">Preço: R$ {produto.preco.toFixed(2)}</p>
                        <p className="text-xs text-gray-400">
                          Criado em: {new Date(produto.data_criacao).toLocaleDateString('pt-BR')}
                        </p>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="space-y-3">
                    {mes.vendas.map((venda) => (
                      <div key={venda.id} className="flex justify-between items-center p-4 bg-gray-50 rounded-lg border">
                        <div>
                          <h3 className="font-medium text-gray-900">{venda.produto_nome}</h3>
                          <p className="text-sm text-gray-500">Quantidade: {venda.quantidade}</p>
                          <p className="text-xs text-gray-400">
                            {new Date(venda.data_venda).toLocaleDateString('pt-BR')} às{' '}
                            {new Date(venda.data_venda).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}
                          </p>
                        </div>
                        <div className="text-right">
                          <p className="text-lg font-semibold text-green-600">R$ {venda.valor_total.toFixed(2)}</p>
                          <p className="text-xs text-gray-500">por unidade: R$ {(venda.valor_total / venda.quantidade).toFixed(2)}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

// Componente Médias de Vendas
const Medias = () => {
  const [medias, setMedias] = useState([]);
  const [produtos, setProdutos] = useState([]);
  const [vendas, setVendas] = useState([]);
  const [historicoVendas, setHistoricoVendas] = useState([]);
  const [mesesDisponiveis, setMesesDisponiveis] = useState({meses_vendas: []});
  const [mesSelectedVendas, setMesSelectedVendas] = useState('todos');
  const [loading, setLoading] = useState(true);
  const [showVendaModal, setShowVendaModal] = useState(false);
  const [formVenda, setFormVenda] = useState({
    produto_id: '',
    quantidade: ''
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [mediasRes, produtosRes, vendasRes, historicoVendasRes, mesesRes] = await Promise.all([
        api.get('/medias'),
        api.get('/produtos'),
        api.get('/vendas'),
        api.get('/historico-vendas'),
        api.get('/meses-disponiveis')
      ]);
      
      setMedias(mediasRes.data);
      setProdutos(produtosRes.data);
      setVendas(vendasRes.data);
      setHistoricoVendas(historicoVendasRes.data);
      setMesesDisponiveis(mesesRes.data);
    } catch (error) {
      console.error('Erro ao buscar dados:', error);
    } finally {
      setLoading(false);
    }
  };

  const getVendasFiltradas = () => {
    if (mesSelectedVendas === 'todos') {
      return vendas;
    }
    
    const [ano, mes] = mesSelectedVendas.split('-');
    return vendas.filter(venda => {
      const dataVenda = new Date(venda.data_venda);
      return dataVenda.getFullYear() === parseInt(ano) && (dataVenda.getMonth() + 1) === parseInt(mes);
    });
  };

  const handleCreateVenda = async (e) => {
    e.preventDefault();
    try {
      await api.post('/vendas', {
        produto_id: formVenda.produto_id,
        quantidade: parseInt(formVenda.quantidade)
      });
      
      setShowVendaModal(false);
      setFormVenda({ produto_id: '', quantidade: '' });
      fetchData();
    } catch (error) {
      console.error('Erro ao criar venda:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-800">Médias de Vendas</h1>
        <button
          onClick={() => setShowVendaModal(true)}
          className="bg-green-500 hover:bg-green-600 text-white px-6 py-2 rounded-lg transition-colors"
        >
          Nova Venda
        </button>
      </div>

      {/* Resumo de Vendas */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-lg">
          <h3 className="text-lg font-semibold text-gray-800">Total de Vendas</h3>
          <p className="text-3xl font-bold text-blue-600">{vendas.length}</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow-lg">
          <h3 className="text-lg font-semibold text-gray-800">Valor Total</h3>
          <p className="text-3xl font-bold text-green-600">
            R$ {vendas.reduce((total, venda) => total + venda.valor_total, 0).toFixed(2)}
          </p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow-lg">
          <h3 className="text-lg font-semibold text-gray-800">Produtos com Vendas</h3>
          <p className="text-3xl font-bold text-purple-600">{medias.length}</p>
        </div>
      </div>

      {/* Tabela de Médias */}
      {medias.length > 0 ? (
        <div className="bg-white rounded-lg shadow-lg overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Produto</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Categoria</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Total Vendas</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Total Valor</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Média Mensal</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Média por Venda</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {medias.map((media) => (
                  <tr key={media.produto_id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{media.produto_nome}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{media.categoria}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{media.total_vendas}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">R$ {media.total_valor.toFixed(2)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{media.media_mensal.toFixed(1)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">R$ {media.media_por_venda.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="bg-white p-8 rounded-lg shadow-lg text-center">
          <p className="text-gray-500">Nenhuma venda registrada ainda.</p>
          <p className="text-sm text-gray-400 mt-2">Crie alguns produtos e registre vendas para ver as médias.</p>
        </div>
      )}

      {/* Histórico de Vendas com Filtro */}
      {vendas.length > 0 && (
        <div className="bg-white rounded-lg shadow-lg">
          <div className="px-6 py-4 border-b">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-semibold text-gray-800">Histórico de Vendas</h2>
              <div className="w-64">
                <select
                  value={mesSelectedVendas}
                  onChange={(e) => setMesSelectedVendas(e.target.value)}
                  className="w-full rounded-md border-gray-300 shadow-sm focus:border-green-500 focus:ring-green-500 text-sm"
                >
                  <option value="todos">Todas as Vendas</option>
                  {mesesDisponiveis.meses_vendas.map((mes) => (
                    <option key={mes.mes_ano} value={mes.mes_ano}>
                      {mes.nome}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>
          <div className="p-6">
            {getVendasFiltradas().length === 0 ? (
              <p className="text-gray-500 text-center py-4">
                {mesSelectedVendas === 'todos' ? 'Nenhuma venda registrada.' : 'Nenhuma venda no período selecionado.'}
              </p>
            ) : (
              <div className="space-y-2 max-h-64 overflow-y-auto">
                {getVendasFiltradas().slice().reverse().map((venda) => (
                  <div key={venda.id} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                    <div>
                      <p className="font-medium">{venda.produto_nome}</p>
                      <p className="text-sm text-gray-500">Quantidade: {venda.quantidade}</p>
                    </div>
                    <div className="text-right">
                      <p className="font-medium">R$ {venda.valor_total.toFixed(2)}</p>
                      <p className="text-sm text-gray-500">
                        {new Date(venda.data_venda).toLocaleDateString('pt-BR')} às{' '}
                        {new Date(venda.data_venda).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
            
            {mesSelectedVendas !== 'todos' && getVendasFiltradas().length > 0 && (
              <div className="mt-4 pt-4 border-t border-gray-200">
                <div className="flex justify-between text-sm text-gray-600">
                  <span>Total de vendas no período:</span>
                  <span className="font-medium">{getVendasFiltradas().length}</span>
                </div>
                <div className="flex justify-between text-sm text-gray-600">
                  <span>Valor total no período:</span>
                  <span className="font-medium text-green-600">
                    R$ {getVendasFiltradas().reduce((total, v) => total + v.valor_total, 0).toFixed(2)}
                  </span>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Modal Nova Venda */}
      {showVendaModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white p-6 rounded-lg w-full max-w-md">
            <h2 className="text-xl font-semibold mb-4">Nova Venda</h2>
            <form onSubmit={handleCreateVenda} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">Produto</label>
                <select
                  value={formVenda.produto_id}
                  onChange={(e) => setFormVenda({ ...formVenda, produto_id: e.target.value })}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-green-500 focus:ring-green-500"
                  required
                >
                  <option value="">Selecione um produto</option>
                  {produtos.map((produto) => (
                    <option key={produto.id} value={produto.id}>
                      {produto.nome} - R$ {produto.preco.toFixed(2)}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Quantidade</label>
                <input
                  type="number"
                  min="1"
                  value={formVenda.quantidade}
                  onChange={(e) => setFormVenda({ ...formVenda, quantidade: e.target.value })}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-green-500 focus:ring-green-500"
                  required
                />
              </div>
              <div className="flex justify-end space-x-2">
                <button
                  type="button"
                  onClick={() => setShowVendaModal(false)}
                  className="px-4 py-2 text-gray-600 border border-gray-300 rounded-md hover:bg-gray-50"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-green-500 text-white rounded-md hover:bg-green-600"
                >
                  Registrar Venda
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

// Componente Sidebar
const Sidebar = ({ currentPage, onNavigate }) => {
  const menuItems = [
    { id: 'dashboard', name: 'Dashboard', icon: '📊' },
    { id: 'produtos', name: 'Produtos', icon: '📦' },
    { id: 'historico', name: 'Histórico', icon: '📅' },
    { id: 'medias', name: 'Médias de Vendas', icon: '📈' }
  ];

  return (
    <div className="bg-gray-800 text-white w-64 min-h-screen">
      <div className="p-6">
        <h1 className="text-xl font-bold">Gerenciamento de Estoque</h1>
      </div>
      <nav className="mt-6">
        {menuItems.map((item) => (
          <button
            key={item.id}
            onClick={() => onNavigate(item.id)}
            className={`w-full text-left px-6 py-3 flex items-center space-x-3 hover:bg-gray-700 transition-colors ${
              currentPage === item.id ? 'bg-gray-700 border-r-4 border-blue-500' : ''
            }`}
          >
            <span className="text-xl">{item.icon}</span>
            <span>{item.name}</span>
          </button>
        ))}
      </nav>
    </div>
  );
};

// Componente Principal
function App() {
  const [currentPage, setCurrentPage] = useState('dashboard');

  const renderPage = () => {
    switch (currentPage) {
      case 'produtos':
        return <Produtos />;
      case 'historico':
        return <Historico />;
      case 'medias':
        return <Medias />;
      default:
        return <Dashboard onNavigate={setCurrentPage} />;
    }
  };

  return (
    <div className="flex min-h-screen bg-gray-100">
      <Sidebar currentPage={currentPage} onNavigate={setCurrentPage} />
      <div className="flex-1 p-8">
        {renderPage()}
      </div>
    </div>
  );
}

export default App;