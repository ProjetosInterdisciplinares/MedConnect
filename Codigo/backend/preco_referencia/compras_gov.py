"""
Acesso aos dados abertos do Compras.gov.br — padrão Adapter.

O restante do sistema depende apenas da interface CatalogoPublico, usada
pela carga do catálogo CATMAT (python manage.py carregar_catmat). O
ComprasGovAdapter a implementa sobre a API pública
dadosabertos.compras.gov.br (Lei 12.527/2011 e Decreto 8.777/2016).
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass

import requests


class FontePrecosError(Exception):
    """Falha ao consultar o Compras.gov.br."""


class FontePrecosIndisponivelError(FontePrecosError):
    """O serviço está fora do ar, lento ou limitou as consultas."""


@dataclass(frozen=True)
class ItemCatalogo:
    codigo: int
    descricao: str
    codigo_classe: int


@dataclass(frozen=True)
class PaginaCatalogo:
    itens: list[ItemCatalogo]
    total_paginas: int


class CatalogoPublico(ABC):
    """O que a carga do catálogo espera: os itens de uma classe, página por página."""

    @abstractmethod
    def listar_catalogo(self, codigo_classe: int, pagina: int) -> PaginaCatalogo:
        ...


class ComprasGovAdapter(CatalogoPublico):
    """Adaptador: chama a API de dados abertos do Compras.gov.br e traduz respostas e erros."""

    URL_BASE = 'https://dadosabertos.compras.gov.br'
    URL_CATALOGO = URL_BASE + '/modulo-material/4_consultarItemMaterial'
    TAMANHO_PAGINA = 500  # máximo aceito pela API
    TEMPO_LIMITE_S = 60

    def listar_catalogo(self, codigo_classe: int, pagina: int) -> PaginaCatalogo:
        dados = self._get(self.URL_CATALOGO, {
            'pagina': pagina,
            'tamanhoPagina': self.TAMANHO_PAGINA,
            'codigoClasse': codigo_classe,
            'statusItem': 'true',
        })
        itens = [
            ItemCatalogo(
                codigo=int(i['codigoItem']),
                descricao=(i.get('descricaoItem') or '').strip(),
                codigo_classe=int(i.get('codigoClasse') or codigo_classe),
            )
            for i in dados.get('resultado') or [] if i.get('codigoItem')
        ]
        return PaginaCatalogo(itens=itens, total_paginas=int(dados.get('totalPaginas') or 0))

    def _get(self, url: str, parametros: dict) -> dict:
        try:
            resposta = requests.get(
                url, params=parametros, timeout=self.TEMPO_LIMITE_S,
                headers={'User-Agent': 'MedConnect/1.0', 'Accept': 'application/json'},
            )
        except requests.RequestException as erro:
            raise FontePrecosIndisponivelError('Não foi possível acessar o Compras.gov.br.') from erro

        if resposta.status_code == 400:
            raise FontePrecosError(f'O Compras.gov.br recusou a consulta: {resposta.text[:200]}')
        if resposta.status_code != 200:
            raise FontePrecosIndisponivelError(f'O Compras.gov.br respondeu {resposta.status_code}.')
        try:
            return resposta.json()
        except ValueError as erro:
            raise FontePrecosIndisponivelError('Resposta inválida do Compras.gov.br.') from erro
