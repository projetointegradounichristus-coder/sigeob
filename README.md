# SIGEOB — Sistema de Gerenciamento Online de Biblioteca

Biblioteca virtual para escolas publicas. Projeto Integrado do curso de Analise e Desenvolvimento de Sistemas - Centro Universitario Christus, 2026.

**Autor:** Daniel Nogueira Brayner

---

## 1. Sobre o projeto

O SIGEOB e um sistema web que permite a alunos e professores de escolas publicas acessar, pesquisar, ler e avaliar livros digitais de qualquer lugar com acesso a internet.

O projeto nasceu da constatacao de que muitas escolas publicas brasileiras nao possuem biblioteca, ou possuem acervos desatualizados e sem controle digital. O SIGEOB digitaliza e moderniza a gestao bibliografica escolar.

## 2. Funcionalidades

### Para alunos
- Criar a propria conta
- Navegar e pesquisar o acervo de livros
- Ler livros digitais (PDF) direto no navegador
- Ter o progresso de leitura salvo automaticamente
- Avaliar livros com nota de 1 a 5 estrelas
- Acompanhar livros em leitura e concluidos ("Meus livros")

### Para professores
- Tudo que o aluno faz, mais:
- Cadastrar, editar e excluir livros do acervo
- Cadastrar e gerenciar usuarios (alunos e professores)
- Acessar o dashboard de relatorios (totais, alunos mais ativos, grafico de acessos)

## 3. Stack tecnologica

- **Back-end:** Python 3.10+ com Flask 3
- **Banco de dados:** PostgreSQL 13+
- **ORM:** SQLAlchemy (Flask-SQLAlchemy)
- **Autenticacao:** Flask-Login com hash de senha (werkzeug)
- **Leitor de PDF:** PDF.js (Mozilla)
- **Front-end:** HTML5, CSS3 e JavaScript puro
- **Tipografia:** Fraunces + DM Sans (Google Fonts)
- **Icones:** Phosphor Icons

## 4. Instalacao

### 4.1. Pre-requisitos
- Python 3.10 ou superior
- PostgreSQL 13 ou superior
- Git

### 4.2. Clonar o projeto
```bash
git clone https://github.com/SEU_USUARIO/sigeob.git
cd sigeob
```

### 4.3. Ambiente virtual

Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

Linux/macOS:
```bash
python -m venv venv
source venv/bin/activate
```

### 4.4. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4.5. Criar o banco no PostgreSQL
```bash
psql -U postgres
CREATE DATABASE sigeob;
\q
```

### 4.6. Configurar variaveis de ambiente

Windows:
```bash
copy .env.example .env
```

Linux/macOS:
```bash
cp .env.example .env
```

Edite o arquivo `.env` com as credenciais do seu PostgreSQL.

### 4.7. Criar tabelas e professor inicial
```bash
python scripts/criar_banco.py
```
O script cria as tabelas e oferece criar o primeiro professor administrador.

### 4.8. Rodar o sistema
```bash
python run.py
```
Acesse: **http://localhost:5000**

## 5. Como usar

1. Apos a instalacao, faca login com a conta de professor criada no setup.
2. Cadastre livros pelo menu "Acervo" > "Novo livro" (envie o PDF e a capa).
3. Cadastre outros usuarios pelo menu "Usuarios" (ou deixe os alunos se cadastrarem sozinhos).
4. Os alunos acessam o acervo, leem os livros e avaliam.
5. Acompanhe o uso da biblioteca pelo "Dashboard".

## 6. Estrutura do projeto

```
sigeob/
├── app/
│   ├── __init__.py            # Application factory + handlers de erro
│   ├── database.py            # Extensoes (SQLAlchemy, Login, Migrate)
│   ├── models/                # Tabelas do banco
│   │   ├── usuario.py
│   │   ├── livro.py
│   │   ├── acesso.py
│   │   ├── avaliacao.py
│   │   └── progresso.py
│   ├── routes/                # Blueprints (grupos de rotas)
│   │   ├── principal.py       # home, sobre
│   │   ├── auth.py            # login, cadastro, perfil
│   │   ├── usuarios.py        # CRUD de usuarios
│   │   ├── livros.py          # CRUD de livros, catalogo, pesquisa
│   │   ├── leitura.py         # leitor PDF, progresso, avaliacao
│   │   └── dashboard.py       # relatorios
│   ├── utils/                 # Funcoes auxiliares
│   │   ├── validadores.py     # validacao de senha, matricula, etc.
│   │   ├── decoradores.py     # controle de permissao
│   │   └── uploads.py         # upload seguro de arquivos
│   ├── templates/             # Telas HTML (Jinja2)
│   └── static/                # CSS, JS, imagens, uploads
├── scripts/
│   └── criar_banco.py
├── config.py
├── run.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 7. Requisitos atendidos

### Requisitos Funcionais
| ID | Descricao | Status |
|----|-----------|--------|
| RF001 | Manter usuario (CRUD) | Atendido |
| RF002 | Manter livro (CRUD) | Atendido |
| RF003 | Acesso a livro digital | Atendido |
| RF004 | Autenticar (matricula + senha, perfis) | Atendido |
| RF005 | Pesquisar livro | Atendido |

### Requisitos Nao Funcionais
| ID | Descricao | Status |
|----|-----------|--------|
| RNF01 | Usabilidade (interface simples e acessivel) | Atendido |
| RNF02 | Portabilidade (web responsiva) | Atendido |
| RNF03 | Seguranca (LGPD, hash de senha) | Atendido |
| RNF04 | Stack Flask + HTML/CSS/JS + PostgreSQL | Atendido |

### Regras de Negocio
| ID | Descricao | Status |
|----|-----------|--------|
| RN001 | Senha forte (8+ chars, maiuscula, minuscula, especial) | Atendido |
| RN002 | Salvamento automatico de progresso | Atendido |
| RN003 | Limitacao de copia (direitos autorais) | Não atendido |
| RN004 | Nao permitir livros duplicados | Atendido |
| RN005 | Avaliacao por estrelas (1 a 5) | Atendido |

## 8. Etapas de desenvolvimento

- [x] Etapa 1 — Fundacao e Modelagem
- [x] Etapa 2 — Autenticacao e Gestao de Usuarios
- [x] Etapa 3 — Gestao do Acervo
- [x] Etapa 4 — Leitura, Progresso e Avaliacao
- [x] Etapa 5 — Acabamento, Responsividade e Entrega

## 9. Mapa de rotas

### Publicas
- `/` — pagina inicial com destaques do acervo
- `/sobre` — sobre o projeto
- `/auth/login` — login
- `/auth/cadastro` — cadastro de aluno
- `/livros/` — catalogo do acervo (pesquisa)
- `/livros/<id>` — detalhes do livro

### Autenticadas
- `/auth/perfil` — perfil do usuario
- `/auth/logout` — sair
- `/leitura/<id>` — leitor de PDF
- `/leitura/<id>/avaliar` — avaliar livro
- `/leitura/meus-livros` — livros em leitura e concluidos

### Somente professor
- `/usuarios/` — gestao de usuarios
- `/livros/novo` — cadastro de livro
- `/livros/<id>/editar` — edicao de livro
- `/dashboard/` — relatorios

## 10. Licenca

Projeto academico — uso educacional.

---

Desenvolvido por Daniel Nogueira Brayner — Centro Universitario Christus, 2026.
