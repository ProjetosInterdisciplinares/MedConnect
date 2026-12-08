# MedConnect 🩺 

Plataforma B2B de negociação de materiais e medicamentos hospitalares.

<img width="867" height="291" alt="MedConnect_CapaDoGitHub" src="https://github.com/user-attachments/assets/ce175ef0-15cd-4e55-bec7-1fb48504f748" />


---

## 📖 Sobre o Projeto

O **MedConnect** é uma plataforma digital desenvolvida para conectar empresas do setor da saúde em um ambiente centralizado, seguro e eficiente para negociação de materiais e medicamentos hospitalares.

A plataforma atua como um marketplace B2B, permitindo que empresas compradoras e anunciantes:

* Cadastrem ou busquem por materiais, medicamentos e produtos hospitalares;
* Publiquem anúncios para negociação;
* Busquem produtos disponíveis no marketplace;
* Enviem propostas comerciais (iniciando uma negociação);
* Utilizem Inteligência Artificial para auxiliar e facilitar alguns processos.
  
O principal objetivo da plataforma é promover uma gestão mais inteligente dos recursos hospitalares, reduzindo desperdícios e facilitando a circulação de insumos entre instituições de saúde.
Além do impacto econômico, o projeto também está alinhado ao Objetivo de Desenvolvimento Sustentável (ODS) número 9 da ONU, que incentiva a inovação e o desenvolvimento de infraestruturas resilientes e sustentáveis.

---
## 👥 Perfis de Usuário

**Administrador:** Responsável pelo gerenciamento geral da plataforma, incluindo controle de usuários e operações do sistema.

**Empresa Anunciante:** Empresa responsável pelo cadastro de insumos e publicação de anúncios para negociação na plataforma.

**Empresa Compradora:** Empresa que busca produtos disponíveis no marketplace, podendo demonstrar interesse e iniciar negociações com as empresas Anunciantes.

(Uma mesma empresa pode ser Compradora e Anunciante).

---
## 🔄 Fluxo Básico de Uso
1. A empresa realiza seu cadastro e solicita seu credenciamento para utilizar a plataforma;
2. Um usuário administrador aprova a solicitação de credenciamento da empresa;
3. A empresa efetua login utilizando CNPJ e senha;
4. Empresas anunciantes cadastram seus insumos e publicam anúncios;
5. Empresas compradoras pesquisam por produtos;
7. A empresa compradora demonstra interesse em um anúncio enviando uma proposta direta ou personalizada;
8. A empresa anunciante analisa a proposta recebida;
9. A proposta pode ser aceita ou recusada;
10. Após o aceite, as empresas são redirecionadas para conversarem entre si;
11. A negociação é concluída externamente à plataforma.
12. A empresa anunciante altera manualmente o status do anuncio para marca-lo como finalizado.
---

## ✨ Funcionalidades Implementadas

### Empresas

* Cadastro de empresas
* Validação de CNPJ
* Login utilizando JWT
* Controle de autenticação

### Materiais e Medicamentos

* Cadastro de materiais
* Cadastro de medicamentos

### Marketplace

* Publicação de anúncios
* Busca de produtos
* Catálogo de insumos disponíveis
* Visualização de detalhes dos anúncios

### Negociações

* Envio de propostas
* Aceite de propostas
* Recusa de propostas
* Controle de status da negociação
* Caixa de propostas recebidas
* Caixa de propostas enviadas

### Inteligência Artificial

* Integração com Google Gemini
* Possibilidade de geração de descrições de anúncios com IA (permitindo alteração do escrito)
* Auxílio na recomendação de anúncios.

---

## 🛡️ Regras de Negócio

* Apenas empresas com autorização serão aceitas para utilizar a plataforma;
* Apenas empresas cadastradas podem acessar o sistema;
* O cadastro exige CNPJ válido;
* Cada anúncio pode conter apenas um tipo de produto;
* Lotes vencidos são automaticamente inativados no momento da publicação do anúncio;
* Materiais e medicamentos exigem o código de referência TUSS.

---

## 🔐 Segurança

* Autenticação baseada em JWT;
* Controle de autorização por perfil;
* Comunicação protegida por HTTPS;
* Registro de acessos e operações do sistema.

---

## 🛠️ Tecnologias Utilizadas

### Backend

* Python
* Django
* Django REST Framework
* PostgreSQL
* JWT Authentication
* Django CORS Headers

### Frontend

* Next.js
* React
* TypeScript
* Tailwind CSS

### Inteligência Artificial

* Google Gemini API

---

## 📂 Estrutura do Projeto

```text
MedConnect
│
├── Codigo
│   ├── backend                 # API Django + Django REST Framework
│   │   ├── app                 # Configurações do projeto (settings, urls)
│   │   ├── authentication      # Login com JWT e controle de acesso
│   │   ├── pessoa_juridica     # Empresas, validação de CNPJ e credenciamento
│   │   ├── mat_med             # Materiais e medicamentos
│   │   ├── anuncio             # Anúncios, catálogo, negociações e anúncio em massa
│   │   ├── creditos            # Carteira, pacotes e transações de créditos
│   │   ├── notificacoes        # Notificações e alertas de interesse
│   │   ├── preco_referencia    # Consulta de preços de referência
│   │   ├── estoque_ia          # Análise de estoque com IA
│   │   ├── gemini_api          # Integração com a API do Google Gemini
│   │   ├── statistics_api      # Estatísticas da plataforma
│   │   ├── manage.py
│   │   ├── requirements.txt
│   │   └── .env.example
│   │
│   ├── frontend                # Aplicação Next.js + React + TypeScript
│   │   ├── public
│   │   └── src
│   │       ├── app             # Rotas (páginas públicas e privadas)
│   │       ├── components      # Componentes reutilizáveis
│   │       ├── hooks           # Hooks customizados
│   │       ├── lib             # Utilitários e autenticação
│   │       ├── server          # Chamadas à API
│   │       └── types           # Tipos TypeScript
│   │
│   └── render.yaml             # Configuração de deploy
│
├── Documentacao                # Diagramas, TAP, EAP, matriz de risco e protótipos
│   ├── docs
│   ├── analise-estoque         # Planilhas de exemplo
│   └── DiagramaDeRede_PDM
│
├── LICENSE
└── README.md
```

## 🚀 Como Executar o Projeto

### ⚙️ Pré-requisitos

Antes de começar, instale:

* [Python](https://www.python.org/downloads/) 3.11 ou 3.12 (recomendado)
* [PostgreSQL](https://www.postgresql.org/download/)
* [Node.js](https://nodejs.org/) 20 ou superior
* [Git](https://git-scm.com/)

---

### Clonar o Repositório

```bash
git clone https://github.com/ProjetosInterdisciplinares/MedConnect.git
cd MedConnect
```

---

### 🐍 Configuração do Ambiente Virtual
Entre na pasta backend do projeto: 

```bash
cd backend
```
### 2. Criar Ambiente Virtual

#### Windows

```bash
python -m venv venv
```

---

### 3. Ativar Ambiente Virtual

#### Windows

```bash
venv\Scripts\activate
```

---

## 📦 Instalar Dependências

### 4. Instalar Dependências do Projeto

```bash
pip install -r requirements.txt
```

---

## 🔐 Configuração do Ambiente

### 5. Criar Arquivo `.env`

Crie um arquivo chamado `.env` na raiz do projeto.

É onde ficará sua chave API:

```env
GEMINI_API_KEY=sua_chave_api
```

---

## 🗄️ Configuração do Banco de Dados

### 6. Criar Banco PostgreSQL

Exemplo:

```sql
CREATE DATABASE medconnect;
```

---

## 🔄 Migrations

### 7. Rodar Migrations

Caso existam alterações nos modelos que ainda não foram versionadas:

```bash
python manage.py makemigrations
```

---

## 8. Executar as Migrations

```bash
python manage.py migrate
```

---

## 👤 Criar Superusuário

### 9. Criar Administrador

```bash
python manage.py createsuperuser
```

---

## ▶️ Executar o Projeto

### 10. Iniciar Servidor Django

```bash
python manage.py runserver
```

Servidor disponível em:

```text
http://127.0.0.1:8000/
```

---

## 💻 Configuração do Frontend

Acesse a pasta do frontend:

```bash
cd frontend
```

---

### 1. Instalar Dependências

```bash
npm install
```

---

### 2. Criar Arquivo .env.local

Crie o arquivo:

```text
.env.local
```

Adicione:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

---

### 3. Executar Frontend

```bash
npm run dev
```

Aplicação disponível em:

```text
http://localhost:3000
```

---

## 🔑 Variáveis de Ambiente

### Backend

```env
GEMINI_API_KEY=sua_chave_api
```

### Frontend

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```
---

## 📸 Telas do Sistema

### Landing Page
<img width="1864" height="848" alt="image" src="https://github.com/user-attachments/assets/ae8c8800-59ef-4a4c-9d9e-661c499adec9" />


### Login / Solicitação de Credenciamento
<img width="1861" height="877" alt="image" src="https://github.com/user-attachments/assets/05a50fcf-4371-4be1-baa9-695da5fe4126" />


### Catálogo / Vitrine de produtos disponiveis
<img width="1852" height="877" alt="image" src="https://github.com/user-attachments/assets/27facb7c-efc0-462b-a8f0-7f4ebab6639b" />


### Publicar Anúncio
<img width="1861" height="689" alt="image" src="https://github.com/user-attachments/assets/730b76cd-105c-418f-b184-3eb601457505" />
<img width="1856" height="884" alt="image" src="https://github.com/user-attachments/assets/fbd66d13-d450-40db-9249-12fec41d1c9b" />


## 📌 Status do Projeto
Projeto desenvolvido como Projeto Interdisciplinar IV (PIIV), com foco na otimização das negociações B2B de materiais e medicamentos hospitalares, promovendo sustentabilidade e redução de desperdícios no setor da saúde.
O software deste projeto caracteriza-se por uma versão demonstrável da plataforma B2B MedConnect para empresas do setor hospitalar, contemplando as funcionalidades de cadastro e autenticação de empresas, gerenciamento de produtos e anúncios e fluxo de negociação, sob responsabilidade da equipe de desenvolvimento do PI.

---

## 👨‍💻 Desenvolvido por
Ana Carolina dos Santos Simões, Andressa Fernanda Fernandes, Beatriz Barros Rodrigues Pereira, Felipe Leme do Prado, Laynne Maria da Silva e Maria Gabriela Bonatto.
