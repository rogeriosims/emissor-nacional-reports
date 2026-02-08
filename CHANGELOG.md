# Changelog

## [1.1.0] - 2026-02-08

### Funcionalidades Adicionadas
- **Detecção de Notas Canceladas e Substituídas**:
  - O sistema agora identifica notas com status "Cancelada" (ícone vermelho) e "Substituída" (ícone amarelo) na listagem.
  - O relatório Excel destaca notas canceladas em VERMELHO e substituídas em LARANJA/AMARELO.
  - Arquivos baixados (XML e PDF) recebem sufixo `_CANCELADA` ou `_SUBSTITUIDA` no nome.
  
- **Organização de Relatórios**:
  - Os arquivos Excel gerados agora são salvos dentro da estrutura de diretórios organizada: `downloads/{CNPJ}/{ANO}/{MES}/`.

- **Reforço na Detecção de Status**:
  - Implementada verificação dupla de status: primeiro pela listagem (ícones) e, como fallback, pelo conteúdo dos painéis de "Evento" dentro do detalhe da nota.

### Correções
- Ajuste na lógica de fallback para garantir que o status da nota seja capturado mesmo se o ícone da listagem falhar (usando o parser da página de detalhes).

---
## [1.0.0] - 2026-02-07
- Versão inicial com coleta de notas emitidas e recebidas.
- Geração de relatório Excel básico.
- Download de XML e PDF.
