from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from creditos.carteira import SaldoInsuficienteError
from mat_med.models import MatMed
from preco_referencia.busca import sugerir_catmat
from preco_referencia.tabela import ConsultaTabelaReferenciaFacade


def erro(mensagem, codigo, **extra):
    return Response({'erro': mensagem, **extra}, status=codigo)


class SugestoesCatmatView(APIView):
    """
    GET ?q=seringa 20ml[&categoria=Medicamento|Material Hospitalar]
    Sugestões de código CATMAT para o nome digitado. Gratuita.
    """
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        itens = sugerir_catmat(request.query_params.get('q', ''), request.query_params.get('categoria'))
        return Response([{'codigo': str(i.codigo), 'descricao': i.descricao} for i in itens])


class ConsultaTabelaReferenciaView(APIView):
    """
    POST {"cd_mat": 12}
    Registros das tabelas de referência SIMPRO/Brasíndice para o insumo
    (na demonstração, valores fictícios). Custo de ConsultarTabelaReferencia,
    cobrado só quando há registros. Disponível ao anunciante e ao comprador.
    """
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        cd_mat = request.data.get('cd_mat')
        if not cd_mat:
            return erro('Informe o insumo a consultar.', status.HTTP_400_BAD_REQUEST)
        try:
            material = MatMed.objects.get(cd_mat=cd_mat)
        except (MatMed.DoesNotExist, ValueError, TypeError):
            return erro('Insumo não encontrado.', status.HTTP_404_NOT_FOUND)

        try:
            resposta = ConsultaTabelaReferenciaFacade().consultar(empresa=request.user, material=material)
        except SaldoInsuficienteError as e:
            return erro(str(e), status.HTTP_402_PAYMENT_REQUIRED, saldo_insuficiente=True)

        return Response(resposta, status=status.HTTP_200_OK)
