#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de exploração manual para NOTAS RECEBIDAS.
Faz login automaticamente e permite navegação guiada para capturar estrutura HTML.
"""
import time
import sys
import io
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv
import os

# Força UTF-8 no Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Carrega variáveis de ambiente
load_dotenv()

def explore_recebidas():
    print("=" * 70)
    print("  EXPLORADOR MANUAL - NOTAS RECEBIDAS DO EMISSOR NACIONAL")
    print("=" * 70)
    print()
    
    with sync_playwright() as p:
        # Inicia navegador
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = context.new_page()
        
        try:
            # --- ETAPA 1: LOGIN ---
            print("ETAPA 1: Fazendo login...")
            login_url = "https://www.nfse.gov.br/EmissorNacional/login"
            page.goto(login_url, wait_until="domcontentloaded")
            time.sleep(2)
            
            # Preenche credenciais
            user = os.getenv("NFSE_USER")
            password = os.getenv("NFSE_PASSWORD")
            
            if not user or not password:
                print("ERRO: Configure NFSE_USER e NFSE_PASSWORD no arquivo .env")
                return
            
            # Campos de login
            user_field = page.query_selector('input#usuario')
            if user_field:
                user_field.fill(user)
                print(f"✓ Usuário preenchido: {user}")
            
            password_field = page.query_selector('input#senha')
            if password_field:
                password_field.fill(password)
                print("✓ Senha preenchida")
            
            # Clica em entrar
            login_button = page.query_selector('button:has-text("Entrar")')
            if login_button:
                login_button.click()
                print("✓ Botão entrar clicado")
                time.sleep(3)
                page.wait_for_load_state("networkidle", timeout=10000)
            
            # Salva screenshot pós-login
            page.screenshot(path="screenshot_recebidas_pos_login.png")
            with open("html_recebidas_pos_login.html", "w", encoding="utf-8") as f:
                f.write(page.content())
            print("✓ Screenshot e HTML salvos: pos_login")
            print()
            
            # --- ETAPA 2: NAVEGAÇÃO PARA NOTAS RECEBIDAS ---
            print("=" * 70)
            print("ETAPA 2: Navegando para NOTAS RECEBIDAS")
            print("=" * 70)
            print()
            
            # Navega diretamente para a URL de notas recebidas
            recebidas_url = "https://www.nfse.gov.br/EmissorNacional/Notas/Recebidas"
            print(f"Acessando: {recebidas_url}")
            page.goto(recebidas_url, wait_until="domcontentloaded")
            time.sleep(3)
            page.wait_for_load_state("networkidle", timeout=10000)
            
            print("✓ Página de notas recebidas carregada")
            print()
            print("INSTRUÇÕES:")
            print("1. Verifique se a página de listagem carregou corretamente")
            print("2. Se necessário, ajuste filtros de data manualmente")
            print("3. Pressione ENTER aqui no terminal quando estiver pronto")
            print()
            
            input(">>> Pressione ENTER quando estiver na listagem de NOTAS RECEBIDAS...")
            
            # Captura URL atual
            current_url = page.url
            print(f"\n✓ URL capturada: {current_url}")
            
            # Salva screenshot e HTML da listagem
            page.screenshot(path="screenshot_recebidas_listagem.png")
            with open("html_recebidas_listagem.html", "w", encoding="utf-8") as f:
                f.write(page.content())
            print("✓ Screenshot e HTML salvos: listagem")
            
            # Análise rápida da estrutura
            print("\n" + "=" * 70)
            print("ANÁLISE RÁPIDA DA LISTAGEM:")
            print("=" * 70)
            
            # Verifica tabela
            table = page.query_selector('table.table')
            if table:
                print("✓ Tabela encontrada: table.table")
                rows = page.query_selector_all('table.table tbody tr')
                print(f"✓ Linhas na tabela: {len(rows)}")
                
                # Verifica se tem data-chave
                rows_with_key = page.query_selector_all('table.table tbody tr[data-chave]')
                print(f"✓ Linhas com [data-chave]: {len(rows_with_key)}")
            else:
                print("⚠ Tabela table.table NÃO encontrada")
            
            # Verifica paginação
            pagination = page.query_selector('.pagination')
            if pagination:
                print("✓ Paginação encontrada: .pagination")
            else:
                print("⚠ Paginação NÃO encontrada")
            
            # Verifica filtros de data
            data_inicio = page.query_selector('input#datainicio')
            data_fim = page.query_selector('input#datafim')
            if data_inicio and data_fim:
                print("✓ Filtros de data encontrados: #datainicio e #datafim")
            else:
                print("⚠ Filtros de data NÃO encontrados ou com IDs diferentes")
            
            print()
            
            # --- ETAPA 3: DETALHE DA NOTA ---
            print("=" * 70)
            print("ETAPA 3: Abrindo detalhe de uma NOTA RECEBIDA")
            print("=" * 70)
            print()
            print("INSTRUÇÕES:")
            print("1. Clique manualmente para abrir os detalhes de UMA nota")
            print("2. Aguarde a página de detalhe carregar")
            print("3. Pressione ENTER aqui no terminal quando o detalhe estiver visível")
            print()
            
            input(">>> Pressione ENTER quando estiver vendo o DETALHE da nota...")
            
            # Captura URL do detalhe
            detail_url = page.url
            print(f"\n✓ URL do detalhe: {detail_url}")
            
            # Salva screenshot e HTML do detalhe
            page.screenshot(path="screenshot_recebidas_detalhe.png")
            with open("html_recebidas_detalhe.html", "w", encoding="utf-8") as f:
                f.write(page.content())
            print("✓ Screenshot e HTML salvos: detalhe")
            
            # Análise da estrutura do detalhe
            print("\n" + "=" * 70)
            print("ANÁLISE RÁPIDA DO DETALHE:")
            print("=" * 70)
            
            # Verifica painéis
            panels = page.query_selector_all('.panel-title')
            if panels:
                print(f"✓ Painéis encontrados: {len(panels)}")
                for i, panel in enumerate(panels[:5], 1):
                    title = panel.inner_text().strip()
                    print(f"  {i}. {title}")
            
            # Verifica botões de download
            btn_xml = page.query_selector('a[data-original-title*="XML"]')
            btn_pdf = page.query_selector('a[data-original-title*="PDF"], a[data-original-title*="DANFSe"]')
            
            if btn_xml:
                print("✓ Botão Download XML encontrado")
            else:
                print("⚠ Botão Download XML NÃO encontrado")
            
            if btn_pdf:
                print("✓ Botão Download PDF encontrado")
            else:
                print("⚠ Botão Download PDF NÃO encontrado")
            
            print()
            print("=" * 70)
            print("EXPLORAÇÃO CONCLUÍDA!")
            print("=" * 70)
            print("\nArquivos gerados:")
            print("  - screenshot_recebidas_pos_login.png")
            print("  - html_recebidas_pos_login.html")
            print("  - screenshot_recebidas_listagem.png")
            print("  - html_recebidas_listagem.html")
            print("  - screenshot_recebidas_detalhe.png")
            print("  - html_recebidas_detalhe.html")
            print()
            print("Próximos passos:")
            print("  1. Abra os arquivos HTML no navegador")
            print("  2. Use F12 para inspecionar os seletores")
            print("  3. Compare com os arquivos de notas emitidas")
            print()
            
            # Aguarda antes de fechar
            input("Pressione ENTER para fechar o navegador...")
            
        except Exception as e:
            print(f"\n❌ ERRO: {e}")
            import traceback
            traceback.print_exc()
            input("\nPressione ENTER para fechar...")
        
        finally:
            browser.close()

if __name__ == "__main__":
    explore_recebidas()
