# Exportador de NFSe - Emissor Nacional

Ferramenta de automação RPA para extração de dados de Notas Fiscais de Serviço Eletrônicas (NFSe) do portal Emissor Nacional, com geração de relatórios em Excel.

## 📑 Índice de Navegação Rápida

- [Características](#-características)
- [Estrutura e Arquivos do Sistema](#%EF%B8%8F-estrutura-e-arquivos-do-sistema)
  - [Arquivos Principais](#-arquivos-principais-core)
  - [Utilitários de Debug](#%EF%B8%8F-utilitários-e-acessórios-de-debug)
  - [Arquivos de Configuração](#-arquivos-de-configuração-e-documentação)
  - [Arquivos Gerados na Execução](#-arquivos-gerados-durante-a-execução)
  - [Arquivos Auxiliares e de Debug](#-arquivos-auxiliares-e-de-debug)
- [Instalação](#-instalação)
- [Configuração](#%EF%B8%8F-configuração)
- [Uso](#-uso)
  - [Comandos Principais](#-comandos-principais)
- [Ajustes Necessários](#-ajustes-necessários)
- [Troubleshooting](#-troubleshooting)

## 📋 Características

- ✅ Automação completa via navegador (Playwright)
- ✅ Login seguro no Emissor Nacional
- ✅ Coleta de todas as notas de um período
- ✅ Paginação automática
- ✅ Extração de todos os campos relevantes
- ✅ **Download automático de XML e PDF**
- ✅ **Organização multi-tenant por CNPJ**
- ✅ Geração de Excel formatado e filtrável
- ✅ Logs detalhados para auditoria
- ✅ Tratamento de erros com retry automático
- ✅ Execução em modo headless ou visível


## 🏗️ Estrutura e Arquivos do Sistema

### 📂 Arquivos Principais (Core)

| Arquivo | Tipo | Descrição | Responsabilidade |
|---------|------|-----------|------------------|
| `main.py` | Core | **Orquestrador Principal** | Ponto de entrada da aplicação. Coordena o fluxo completo: autenticação → navegação → extração → relatório |
| `auth.py` | Core | **Módulo de Autenticação** | Gerencia login automático no Emissor Nacional com Playwright |
| `scraper.py` | Core | **Motor de Coleta** | Navega pelo site, faz busca de notas, gerencia paginação e abre detalhes |
| `parser.py` | Core | **Extrator de Dados** | Extrai todos os campos das notas (identificação, valores, prestador, tomador, retenções) |
| `excel.py` | Core | **Gerador de Relatórios** | Cria planilhas Excel formatadas com cabeçalhos, filtros e ajuste de colunas |
| `config.py` | Core | **Gerenciador de Configurações** | Carrega e valida variáveis de ambiente do arquivo `.env` |

### 🛠️ Utilitários e Acessórios de Debug

| Arquivo | Tipo | Descrição | Quando Usar |
|---------|------|-----------|-------------|
| `debug_selectors.py` | **Debug** | **Capturador de Estrutura HTML** | Use quando os seletores CSS/XPath precisarem ser ajustados. Faz login, abre uma nota e salva HTML completo + screenshot para análise |
| `explore_manual.py` | **Debug** | **Explorador Manual Interativo** | Use para navegação manual guiada. Faz login automaticamente e permite que você navegue livremente, salvando HTML e screenshots de páginas específicas |
| `install.sh` | **Instalação** | **Script de Instalação Automatizada** | Instalador bash que configura ambiente virtual, instala dependências Python e navegadores Playwright (Linux/Mac) |

#### 🔍 Como usar `debug_selectors.py`

```bash
python debug_selectors.py
```

**O que faz:**
1. ✅ Faz login automaticamente
2. ✅ Navega para consulta de notas
3. ✅ Abre a primeira nota disponível
4. ✅ Salva HTML completo: `html_nota_detalhe_completo.html`
5. ✅ Salva screenshot: `nota_debug.png`
6. ✅ Analisa e lista elementos automaticamente (inputs, tabelas, IDs/classes)
7. ✅ Fornece exemplos de seletores CSS

**Arquivos gerados:**
- `html_nota_detalhe_completo.html` - Estrutura HTML completa da nota
- `nota_debug.png` - Screenshot da página de detalhe

**Use quando:**
- Seletores pararem de funcionar (site mudou)
- Precisar adicionar novos campos para extração
- Estiver ajustando o script para novo layout

#### 🧭 Como usar `explore_manual.py`

```bash
python explore_manual.py
```

**O que faz:**
1. ✅ Faz login automaticamente
2. ⏸️ Pausa para você navegar até a **listagem de notas**
3. ✅ Salva HTML + screenshot da listagem
4. ⏸️ Pausa para você abrir os **detalhes de uma nota**
5. ✅ Salva HTML + screenshot dos detalhes

**Arquivos gerados:**
- `screenshot_pos_login.png` / `html_pos_login.html`
- `screenshot_listagem.png` / `html_listagem.html`
- `screenshot_nota_detalhe.png` / `html_nota_detalhe.html`

**Use quando:**
- Estiver configurando pela primeira vez
- Precisar mapear o fluxo completo de navegação
- Quiser explorar diferentes páginas/funcionalidades
- Precisar identificar seletores de múltiplas telas

### 📄 Arquivos de Configuração e Documentação

| Arquivo | Tipo | Descrição |
|---------|------|-----------|
| `.env.example` | Configuração | Template de configuração com todas as variáveis disponíveis |
| `.env` | Configuração | **Credenciais e configurações reais** (não versionado no git) |
| `requirements.txt` | Dependências | Lista de pacotes Python necessários (playwright, openpyxl, python-dotenv) |
| `README.md` | Documentação | Documentação técnica completa do sistema (este arquivo) |
| `QUICKSTART.md` | Documentação | Guia rápido de instalação e uso básico |
| `.gitignore` | Git | Define arquivos a serem ignorados (`.env`, logs, Excel, screenshots, etc.) |

### 📊 Arquivos Gerados Durante a Execução

| Padrão | Tipo | Descrição |
|--------|------|-----------|
| `NFSe_Report_YYYYMMDD_HHMMSS.xlsx` | Relatório | Planilha Excel com todas as notas extraídas |
| `nfse_export_YYYYMMDD_HHMMSS.log` | Log | Log detalhado da execução (debug, informações, erros) |
| `downloads/{CNPJ}/{ANO}/{MES}/` | Downloads | Estrutura de pastas organizadas por CNPJ/período |
| `downloads/{CNPJ}/{ANO}/{MES}/YYYY-MM-DD_NFSe_{NUM}.xml` | XML | Arquivo XML da NFSe |
| `downloads/{CNPJ}/{ANO}/{MES}/YYYY-MM-DD_NFSe_{NUM}.pdf` | PDF | DANFSe em PDF |

### 🔧 Arquivos Auxiliares e de Debug

Estes arquivos são gerados pelos utilitários de debug e análise:

| Arquivo | Gerado por | Finalidade | Uso |
|---------|------------|------------|-----|
| `html_nota_detalhe_completo.html` | `debug_selectors.py` | HTML completo da página de detalhe da nota | Abrir no navegador + F12 para inspecionar seletores |
| `nota_debug.png` | `debug_selectors.py` | Screenshot da página de detalhe | Visualizar layout e identificar elementos visualmente |
| `screenshot_pos_login.png` | `explore_manual.py` | Screenshot após login | Validar autenticação e página inicial |
| `html_pos_login.html` | `explore_manual.py` | HTML da página após login | Inspecionar estrutura da dashboard/menu |
| `screenshot_listagem.png` | `explore_manual.py` | Screenshot da lista de notas | Identificar estrutura da tabela de resultados |
| `html_listagem.html` | `explore_manual.py` | HTML da página de listagem | Inspecionar seletores da tabela e paginação |
| `screenshot_nota_detalhe.png` | `explore_manual.py` | Screenshot dos detalhes da nota | Visualizar campos e layout da nota |
| `html_nota_detalhe.html` | `explore_manual.py` | HTML da página de detalhe | Inspecionar todos os campos da nota |

**💡 Dica de Uso:**
1. Abra os arquivos `.html` no seu navegador Chrome/Firefox
2. Pressione **F12** para abrir DevTools
3. Use o seletor de elementos (ícone 🔍) para clicar nos campos desejados
4. Copie o seletor CSS/XPath (botão direito → Copy → Copy selector)
5. Cole nos arquivos .py correspondentes

**🎯 Quando usar cada ferramenta:**
- **`debug_selectors.py`**: Quando você só precisa ajustar os campos de extração de uma nota
- **`explore_manual.py`**: Quando você precisa mapear todo o fluxo ou múltiplas páginas


### 🎯 Arquitetura Simplificada

```
┌─────────────────────────────────────────────────────────────┐
│                         main.py                             │
│                  (Orquestrador Principal)                   │
└──────────────┬──────────────────────────────────────────────┘
               │
    ┌──────────┼──────────┬──────────┬──────────┬─────────────┐
    │          │          │          │          │             │
    ▼          ▼          ▼          ▼          ▼             ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐  ┌──────────┐
│config  │ │ auth   │ │scraper │ │parser  │ │ excel  │  │ .env     │
│  .py   │ │  .py   │ │  .py   │ │  .py   │ │  .py   │  │          │
└────────┘ └────────┘ └────────┘ └────────┘ └────────┘  └──────────┘
   ▲                                                           │
   └───────────────────────────────────────────────────────────┘
                    (Carrega configurações)

Utilitários de Debug (Uso Independente):
┌──────────────────────┐  ┌────────────────────┐
│ debug_selectors.py   │  │ explore_manual.py  │
│ (Captura Automática) │  │ (Exploração Guiada)│
└──────────────────────┘  └────────────────────┘
```

## 🚀 Instalação

### 1. Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### 2. Clonar ou criar o projeto

```bash
cd /home/dev2/workspace/cloudpark-info-work/POC/nfse-nacional-report
```

### 3. Criar ambiente virtual

```bash
python3 -m venv venv
```

### 4. Ativar ambiente virtual

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

### 5. Instalar dependências

```bash
pip install -r requirements.txt
```

### 6. Instalar navegadores do Playwright

```bash
playwright install chromium
```

## ⚙️ Configuração

### 1. Criar arquivo de configuração

Copie o arquivo de exemplo e edite com suas credenciais:

```bash
cp .env.example .env
```

### 2. Editar `.env`

```env
# Credenciais do Emissor Nacional
NFSE_USER=seu_cpf_ou_cnpj
NFSE_PASSWORD=sua_senha

# Período de busca (formato: YYYY-MM-DD)
DATA_INICIO=2026-01-01
DATA_FIM=2026-01-31

# Configurações do navegador
HEADLESS=false          # true para execução sem interface gráfica
TIMEOUT=30000           # Timeout em milissegundos

# Configurações de comportamento
DELAY_ENTRE_NOTAS=1.5   # Delay entre notas (segundos)
MAX_RETRIES=3           # Máximo de tentativas em caso de erro

# Configurações de Download
DOWNLOAD_BASE_DIR=downloads  # Diretório base (ex: c:\notas, downloads)
DOWNLOAD_XML=true            # Baixar arquivos XML
DOWNLOAD_PDF=true            # Baixar arquivos PDF (DANFSe)
```

### Estrutura de Arquivos Baixados

Os arquivos são organizados automaticamente:

```
{DOWNLOAD_BASE_DIR}/
  └── {CNPJ_PRESTADOR}/
      └── {ANO}/
          └── {MES}/
              ├── 2025-12-15_NFSe_221.xml
              ├── 2025-12-15_NFSe_221.pdf
              ├── 2025-12-10_NFSe_219.xml
              └── 2025-12-10_NFSe_219.pdf
```

**Exemplo:**
- Diretório padrão: `downloads/16701716000156/2025/12/`
- Diretório customizado: `c:\notas\16701716000156/2025/12/`
```

## 🎯 Uso

### 📋 Comandos Principais

| Comando | Finalidade | Quando Usar |
|---------|------------|-------------|
| `python main.py` | **Execução Normal** - Coleta notas e gera relatório Excel | Uso diário/produção |
| `python debug_selectors.py` | **Debug Automático** - Captura HTML e analisa primeira nota | Ajustar seletores rapidamente |
| `python explore_manual.py` | **Exploração Manual** - Navegação guiada com capturas | Mapear fluxo completo ou novas páginas |
| `./install.sh` (Linux/Mac) | **Instalação Automatizada** - Configura ambiente completo | Primeira instalação |

### Execução básica

```bash
python main.py
```

ou

```bash
python3 main.py
```

### Execução com log visível

Por padrão, os logs são salvos em arquivo e exibidos no console. Para acompanhar a execução:

```bash
python main.py
```

### Modo headless (sem interface gráfica)

Edite `.env` e defina:
```env
HEADLESS=true
```

## 📊 Saída

### Arquivos gerados

1. **Excel**: `downloads/{CNPJ}/{ANO}/{MES}/NFSe_Report_YYYYMMDD_HHMMSS.xlsx`
   - Planilha formatada com todas as notas
   - **Sinalização Visual**: Notas Canceladas (Vermelho) e Substituídas (Laranja)
   - Cabeçalho destacado e colunas ajustadas
   - Filtros automáticos

2. **XML/PDF** (se habilitado): `downloads/{CNPJ}/{ANO}/{MES}/`
   - Arquivos XML da NFSe
   - Arquivos PDF (DANFSe)
   - Nomenclatura: `YYYY-MM-DD_NFSe_{NUMERO}.{ext}`

3. **Log**: `nfse_export_YYYYMMDD_HHMMSS.log`
   - Registro detalhado da execução
   - Útil para debug e auditoria

### Campos extraídos

- **Identificação**: Número, Data de Emissão, Código de Verificação
- **Prestador**: Razão Social, CNPJ, Município
- **Tomador**: Razão Social, CPF/CNPJ, Município
- **Valores**: Serviços, Deduções, Base de Cálculo, Alíquota, ISS
- **Retenções**: PIS, COFINS, INSS, IR, CSLL
- **Outros**: Código do Serviço, Discriminação, Situação

## 🔧 Ajustes Necessários

⚠️ **IMPORTANTE**: Os seletores CSS/XPath nos módulos são **GENÉRICOS** e precisam ser ajustados após inspeção do site real.

### Onde ajustar

1. **auth.py** (linhas 62-89)
   - Seletores dos campos de login
   - Ajustar após inspecionar a página de login

2. **scraper.py** (linhas 32-105)
   - Seletores da tabela de resultados
   - Seletores de paginação
   - Ajustar após inspecionar a página de consulta

3. **parser.py** (linhas 76-269)
   - Seletores de cada campo da nota
   - Ajustar após inspecionar a página de detalhe da nota

### Como ajustar

1. Execute o script com `HEADLESS=false`
2. Quando o navegador abrir, pressione **F12** (DevTools)
3. Inspecione os elementos da página
4. Copie os seletores corretos (ID, classe, nome, etc.)
5. Substitua nos arquivos Python

## 🐛 Troubleshooting

### Erro: "Campo de usuário não encontrado"

**Solução**: Ajuste os seletores em `auth.py` conforme o site real.

### Erro: "Nenhuma nota encontrada"

**Possíveis causas**:
1. Período sem notas emitidas
2. Seletores da tabela incorretos (ajuste em `scraper.py`)
3. Formulário de filtros não foi preenchido corretamente

### Erro: "Campos não extraídos"

**Solução**: Ajuste os seletores em `parser.py` para os campos específicos que falharam (o log indica quais).

### Navegador não abre

**Solução**:
```bash
playwright install chromium --force
```

### Erro de timeout

**Solução**: Aumente o `TIMEOUT` no arquivo `.env`:
```env
TIMEOUT=60000
```

## 📝 Melhores Práticas

1. **Teste primeiro com período curto** (ex: 1 semana)
2. **Execute com `HEADLESS=false`** na primeira vez para observar
3. **Ajuste os delays** se o site for lento
4. **Monitore os logs** para identificar problemas
5. **Faça backup** dos arquivos gerados

## 🔒 Segurança

- ✅ Credenciais armazenadas em `.env` (ignorado pelo git)
- ✅ Sem hardcoding de senhas
- ✅ Usa as mesmas permissões do usuário autenticado
- ✅ Não burla segurança ou autenticação
- ✅ Apenas automatiza ações manuais

## 🚧 Próximas Melhorias

- [ ] Exportação para CSV
- [ ] Filtros por prestador/tomador
- [ ] Execução agendada (cron)
- [ ] Interface gráfica (GUI)
- [ ] Download de notas tomadas
- [ ] Integração com sistemas contábeis
- [ ] Verificação de duplicatas em re-execução

## 📄 Licença

Este projeto é para uso interno e automação de processos legítimos. Respeite os Termos de Uso do Emissor Nacional.

## 🤝 Contribuição

Para ajustar seletores ou melhorar a ferramenta:

1. Teste as alterações localmente
2. Documente as mudanças
3. Atualize este README se necessário

## 📞 Suporte

Em caso de dúvidas ou problemas:

1. Verifique os logs gerados
2. Consulte a seção Troubleshooting
3. Valide os seletores com DevTools (F12)

---

**Desenvolvido com** 🐍 Python + 🎭 Playwright
