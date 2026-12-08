"""Testes do login de empresas (CNPJ) e do acesso administrativo (e-mail)."""
from django.contrib.auth.hashers import make_password
from django.test import TestCase
from rest_framework.test import APIClient

from pessoa_juridica.models import PessoaJuridica

SENHA = 'Senha@123'


def empresa(n, admin=False, status='ATIVA'):
    return PessoaJuridica.objects.create(
        nm_pessoaj=f'Hospital {n}', email_pj=f'{n}@t.com', senha_pj=make_password(SENHA),
        resp_tec='R', nr_cnpj=f'{n:014d}', razao_social=f'Hospital {n}', status=status, is_admin=admin,
    )


class LoginEmpresaTests(TestCase):
    URL = '/authentication/login'

    def setUp(self):
        self.api = APIClient()
        self.empresa = empresa(1)
        self.admin = empresa(2, admin=True)

    def test_empresa_entra_com_cnpj(self):
        r = self.api.post(self.URL, {'cnpj': self.empresa.nr_cnpj, 'password': SENHA}, format='json')
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.data['is_admin'])
        self.assertIn('access', r.data)

    def test_admin_nao_entra_pelo_cnpj(self):
        r = self.api.post(self.URL, {'cnpj': self.admin.nr_cnpj, 'password': SENHA}, format='json')
        self.assertEqual(r.status_code, 401)


class LoginAdminTests(TestCase):
    URL = '/authentication/login/admin'

    def setUp(self):
        self.api = APIClient()
        self.empresa = empresa(1)
        self.admin = empresa(2, admin=True)

    def test_admin_entra_com_email(self):
        r = self.api.post(self.URL, {'email': '2@T.com', 'password': SENHA}, format='json')
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.data['is_admin'])
        self.assertEqual(r.data['id'], self.admin.cd_pessoaj)

    def test_senha_errada(self):
        r = self.api.post(self.URL, {'email': '2@t.com', 'password': 'errada'}, format='json')
        self.assertEqual(r.status_code, 401)

    def test_empresa_comum_nao_entra_como_admin(self):
        r = self.api.post(self.URL, {'email': '1@t.com', 'password': SENHA}, format='json')
        self.assertEqual(r.status_code, 401)

    def test_admin_bloqueado_nao_entra(self):
        self.admin.status = 'BLOQUEADA'
        self.admin.save()
        r = self.api.post(self.URL, {'email': '2@t.com', 'password': SENHA}, format='json')
        self.assertEqual(r.status_code, 401)

    def test_campos_obrigatorios(self):
        r = self.api.post(self.URL, {'email': ''}, format='json')
        self.assertEqual(r.status_code, 400)
