#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug automático para NOTAS RECEBIDAS - captura estrutura sem interação manual.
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

def debug_auto_recebidas():
    print("=" * 70)
    print("  DEBUG AUTOMÁTICO - NOTAS RECEBIDAS")
    print("=" * 70)
    print()
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = context.new_page()
        
        try:
            # --- LOGIN ---
            print("1. Fazendo login...")
            page.goto("https://www.nfse.gov.br/EmissorNacional/login", wait_until="domcontentloaded")
            time.sleep(2)
            
            user = os.getenv("NFSE_USER")
            password = os.getenv("NFSE_PASSWORD")
            
            if not user or not password:
                print("ERRO: Configure NFSE_USER e NFSE_PASSWORD no .env")
                return
            
            # Preenche login
            page.fill('input#Inscricao', user)
            page.fill('input#Senha', password)
            page.click('button:has-text("Entrar")')
            time.sleep(4)
            page.wait_for_load_state("networkidle", timeout=15000)
            print("   ✓ Login realizado")
            
            # --- NAVEGA PARA NOTAS RECEBIDAS ---
            print("\n2. Navegando para Notas Recebidas...")
            recebidas_url = "https://www.nfse.gov.br/EmissorNacional/Notas/Recebidas"
            page.goto(recebidas_url, wait_until="domcontentloaded")
            time.sleep(3)
            page.wait_for_load_state("networkidle", timeout=15000)
            print(f"   ✓ Página carregada: {page.url}")
            
            # Salva listagem
            page.screenshot(path="debug_recebidas_listagem.png", full_page=True)
            with open("debug_recebidas_listagem.html", "w", encoding="utf-8") as f:
                f.write(page.content())
            print("   ✓ Salvos: debug_recebidas_listagem.png/html")
            
            # Análise rápida
            print("\n3. Analisando estrutura da LISTAGEM:")
            print("-" * 70)
            
            # Verifica tabela
            table = page.query_selector('table.table')
            if table:
                print("   ✓ Tabela encontrada: table.table")
                rows = page.query_selector_all('table.table tbody tr')
                print(f"   ✓ Total de linhas (tr): {len(rows)}")
                
                rows_with_key = page.query_selector_all('table.table tbody tr[data-chave]')
                print(f"   ✓ Linhas com [data-chave]: {len(rows_with_key)}")
                
                # Primeira linha com data
                first_row = page.query_selector('table.table tbody tr[data-chave]')
                if first_row:
                    print("\n   Primeira linha encontrada:")
                    print(f"   - data-chave: {first_row.get_attribute('data-chave')}")
                    print(f"   - data-valor: {first_row.get_attribute('data-valor')}")
                    
                    # Link de visualizar
                    link = first_row.query_selector('a[href*="Visualizar"]')
                    if link:
                        visualizar_url = link.get_attribute('href')
                        print(f"   - Link visualizar: {visualizar_url}")
                        
                        # --- ABRE DETALHE DA PRIMEIRA NOTA ---
                        print("\n4. Abrindo detalhe da primeira nota...")
                        if visualizar_url.startswith('/'):
                            visualizar_url = 'https://www.nfse.gov.br' + visualizar_url
                        
                        page.goto(visualizar_url, wait_until="domcontentloaded")
                        time.sleep(3)
                        page.wait_for_load_state("networkidle", timeout=10000)
                        print(f"   ✓ Detalhe carregado: {page.url}")
                        
                        # Salva detalhe
                        page.screenshot(path="debug_recebidas_detalhe.png", full_page=True)
                        with open("debug_recebidas_detalhe.html", "w", encoding="utf-8") as f:
                            f.write(page.content())
                        print("   ✓ Salvos: debug_recebidas_detalhe.png/html")
                        
                        # Análise do detalhe
                        print("\n5. Analisando estrutura do DETALHE:")
                        print("-" * 70)
                        
                        panels = page.query_selector_all('.panel-title')
                        if panels:
                            print(f"   ✓ Painéis encontrados: {len(panels)}")
                            for i, panel in enumerate(panels[:8], 1):
                                title = panel.inner_text().strip()
                                print(f"      {i}. {title}")
                        
                        # Botões de download
                        btn_xml = page.query_selector('a[data-original-title*="XML"]')
                        btn_pdf = page.query_selector('a[data-original-title*="PDF"], a[data-original-title*="DANFSe"]')
                        
                        print(f"\n   Botão XML: {'✓ Encontrado' if btn_xml else '✗ NÃO encontrado'}")
                        print(f"   Botão PDF: {'✓ Encontrado' if btn_pdf else '✗ NÃO encontrado'}")
            else:
                print("   ✗ ERRO: Tabela table.table NÃO encontrada!")
            
            # Paginação
            pagination = page.query_selector('.pagination')
            print(f"\n   Paginação: {'✓ Encontrada' if pagination else '✗ NÃO encontrada'}")
            
            # Filtros
            data_inicio = page.query_selector('input#datainicio')
            data_fim = page.query_selector('input#datafim')
            print(f"   Filtros de data: {'✓ Encontrados' if (data_inicio and data_fim) else '✗ NÃO encontrados'}")
            
            print("\n" + "=" * 70)
            print("ANÁLISE CONCLUÍDA!")
            print("=" * 70)
            print("\nArquivos gerados:")
            print("  - debug_recebidas_listagem.html/.png")
            print("  - debug_recebidas_detalhe.html/.png")
            print("\nPróximo passo: Comparar com arquivos de notas EMITIDAS")
            print("=" * 70)
            
            time.sleep(2)
            
        except Exception as e:
            print(f"\n❌ ERRO: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            browser.close()

if __name__ == "__main__":
    debug_auto_recebidas()
