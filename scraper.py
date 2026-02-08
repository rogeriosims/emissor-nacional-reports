"""
Módulo de scraping de NFSe.
Navega pelo site, pagina resultados e coleta as notas.
"""
import logging
import time
import os
import re
from datetime import datetime
from typing import List, Dict
from urllib.parse import urljoin
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout
from config import Config
from parser import extract_note_data

logger = logging.getLogger(__name__)


def navigate_to_query_page(page: Page, note_type: str = "emitidas"):
    """
    Navega até a página de consulta de notas.
    
    Args:
        page: Página do Playwright
        note_type: "emitidas" ou "recebidas"
    """
    logger.info(f"Navegando para página de consulta de notas {note_type}...")
    
    # Escolhe URL baseado no tipo
    if note_type == "recebidas":
        query_url = Config.QUERY_URL_RECEBIDAS
    else:
        query_url = Config.QUERY_URL_EMITIDAS
    
    try:
        # NOTA: Os seletores abaixo são GENÉRICOS
        # Para ajuste fino, execute debug_selectors.py
        
        # Aguarda a página carregar completamente após login
        page.wait_for_load_state('networkidle', timeout=Config.TIMEOUT)
        time.sleep(1)
        
        # Navega para a página de consulta
        logger.info(f"Acessando: {query_url}")
        page.goto(query_url, timeout=Config.TIMEOUT, wait_until='networkidle')
        time.sleep(2)
        
        # Página deve ter os filtros de data
        page.wait_for_selector('input#datainicio', timeout=Config.TIMEOUT)
        page.wait_for_selector('input#datafim', timeout=Config.TIMEOUT)
        
        logger.info(f"✅ Página de {note_type} carregada com sucesso")
        
        
        logger.info(f"✅ Página de {note_type} carregada com sucesso")
        
        # A responsabilidade de preencher filtros agora é EXCLUSIVA da função fill_date_filters
        # para evitar dupla aplicação e recarregamentos desnecessários.
        
        logger.info("Página de consulta pronta")
        

    except Exception as e:
        logger.error(f"Erro ao navegar para página de {note_type}: {e}")
        raise


def fill_date_filters(page: Page):
    """
    Preenche os filtros de data na página de consulta.
    """
    
    try:
        # Converte datas de YYYY-MM-DD para DD/MM/YYYY
        start_date_br = datetime.strptime(Config.START_DATE, "%Y-%m-%d").strftime("%d/%m/%Y")
        end_date_br = datetime.strptime(Config.END_DATE, "%Y-%m-%d").strftime("%d/%m/%Y")
        
        logger.info(f"Preenchendo filtros de data: {start_date_br} até {end_date_br}")
        
        # Garante que inputs estão visíveis e interativos
        page.wait_for_selector('input#datainicio', state='visible', timeout=10000)
        
        # Data Início
        page.fill('input#datainicio', start_date_br, force=True)
        
        # Data Fim
        page.fill('input#datafim', end_date_br, force=True)
        
        # Clica em filtrar/pesquisar
        # Seletor genérico para botão de filtrar
        # Tenta encontrar botão com texto "Filtrar" ou "Pesquisar" ou ícone de lupa
        filter_btn = page.query_selector('button:has-text("Filtrar")') or \
                     page.query_selector('button:has-text("Pesquisar")') or \
                     page.query_selector('button[type="submit"]')
                     
        if filter_btn:
            logger.info("Clicando em filtrar...")
            filter_btn.click()
            
            # Aguarda recarregamento da tabela
            page.wait_for_load_state('networkidle', timeout=Config.TIMEOUT)
            time.sleep(1)
        else:
            logger.warning("Botão de filtrar não encontrado!")
            
    except Exception as e:
        logger.error(f"Erro ao preencher filtros de data: {e}")
        raise


def get_notes_from_current_page(page: Page, note_type: str = "emitidas") -> List[Dict]:
    """
    Extrai dados de todas as notas visíveis na página atual.
    Usa estratégia de coletar URLs primeiro para evitar erros de referência (stale element).
    
    Args:
        page: Página do Playwright
        note_type: "emitidas" ou "recebidas"
    
    Returns:
        Lista de dicionários com dados das notas
    """
    notes = []
    
    try:
        # Tenta detectar se não há registros RAPIDAMENTE
        try:
            # Verifica se existe aviso de "Nenhum registro encontrado"
            # Classe observada: .sem-registros ou texto na tabela
            no_records = page.query_selector('.sem-registros')
            if no_records and no_records.is_visible():
                logger.info("ℹ️ Nenhum registro encontrado nesta pesquisa.")
                return []
        except:
            pass

        # Aguarda a tabela carregada (se não detectou "sem registros")
        try:
            page.wait_for_selector('table.table tbody tr[data-chave]', timeout=15000)
        except PlaywrightTimeout:
            # Se explodiu o tempo e não achou tabela, confere uma última vez se é "sem registros"
            if page.query_selector('.sem-registros'):
                 logger.info("ℹ️ Nenhum registro encontrado (confirmado após wait).")
                 return []
            raise # Re-lança se for erro de carregamento mesmo
            
        time.sleep(1)
        
        # Coleta URLs de visualização de todas as notas na página
        # Isso evita manter referências a elementos DOM que expiram ao navegar
        rows = page.query_selector_all('table.table tbody tr[data-chave]')
        
        # Estrutura para guardar dados básicos + link para evitar perder contexto
        notes_to_process = []
        
        for row in rows:
            link_el = row.query_selector('a:has-text("Visualizar")')
            if link_el:
                href = link_el.get_attribute('href')
                if href:
                    # Verifica status de cancelamento OU substituição na listagem
                    # Seletor: td.td-situacao img[src*="tb-cancelada.svg"] ou img[src*="tb-subs.svg"]
                    status_detected = 'NORMAL'
                    
                    try:
                        situacao_cancelada = row.query_selector('td.td-situacao img[src*="tb-cancelada"]')
                        situacao_substituida = row.query_selector('td.td-situacao img[src*="tb-subs"]')
                        
                        if situacao_cancelada:
                            status_detected = 'CANCELADA'
                        elif situacao_substituida:
                            status_detected = 'SUBSTITUIDA'
                    except:
                        pass
                        
                    notes_to_process.append({
                        'href': href,
                        'status': status_detected
                    })
        
        logger.info(f"Encontradas {len(notes_to_process)} notas para processar na página")
        
        # URL da listagem para retorno garantido, será usada como base para resolver links relativos
        current_list_url = page.url
        
        # Para cada link de nota
        for idx, note_item in enumerate(notes_to_process, 1):
            href = note_item['href']
            status_listagem = note_item['status']
            
            try:
                # CORREÇÃO DEFINITIVA DE URL:
                # Usa urljoin para resolver caminhos relativos corretamente baseados na URL ATUAL.
                # Se href for absoluto, urljoin usa ele. Se for relativo, combina com current_list_url.
                full_url = urljoin(current_list_url, href)
                
                logger.debug(f"Nota {idx}/{len(notes_to_process)}: Acessando {full_url} ({status_listagem})")
                
                # Navegação explícita
                try:
                    page.goto(full_url, timeout=Config.TIMEOUT, wait_until='domcontentloaded')
                except Exception as ex:
                    logger.error(f"Erro ao acessar URL {full_url}: {ex}")
                    continue
                
                # Aguarda página de detalhes carregar
                try:
                    # Espera elemento chave da nota
                    page.wait_for_selector('.panel-title, .alert-danger', timeout=15000)
                    time.sleep(1) # Estabilidade
                    
                    # Verifica se deu erro na página
                    content = page.content()
                    if "Ocorreu um erro" in content or "Não foi possível" in content:
                         logger.warning(f"Nota {idx}: Erro exibido na página de detalhes")
                         continue

                    # Extrai dados
                    note_data = extract_note_data(page)
                    
                    # Sobrescreve/Define status baseado na listagem (mais confiável PARA IMAGEM)
                    # Mas se o parser detectou via PAINEL, respeitamos o parser também.
                    
                    status_parser = note_data.get('situacao', 'NORMAL').upper()
                    
                    if status_listagem in ['CANCELADA', 'SUBSTITUIDA']:
                        # Listagem "viu" o ícone, então força
                        note_data['situacao'] = status_listagem
                    elif status_parser in ['CANCELADA', 'SUBSTITUIDA']:
                         # Listagem não viu, mas parser viu painel -> Mantém parser
                         pass
                    elif not note_data.get('situacao'):
                        note_data['situacao'] = 'NORMAL'
                        
                    # Re-lê para log e nome de arquivo
                    final_status = note_data.get('situacao')
                    
                    if note_data:
                        notes.append(note_data)
                        logger.info(f"Nota {idx}/{len(notes_to_process)}: ✅ NFSe {note_data.get('numero_nfse', 'N/A')} - {note_data.get('numero_dps', 'N/A')}")
                        
                        # Download de arquivos
                        if Config.DOWNLOAD_XML or Config.DOWNLOAD_PDF:
                            download_note_files(page, note_data, Config.DOWNLOAD_BASE_DIR, note_type)
                    else:
                        logger.warning(f"Nota {idx}: Falha ao extrair dados (extract_note_data retornou None)")
                    
                except PlaywrightTimeout:
                    logger.error(f"Nota {idx}: Timeout aguardando detalhes")
                
            except Exception as e:
                logger.error(f"Nota {idx}: Erro genérico ao processar - {str(e)}")
            
            finally:
                # SEMPRE tenta voltar para a listagem para garantir o próximo loop
                try:
                    # Se estamos na mesma URL da listagem, não precisa fazer nada (erro de antes)
                    if page.url == current_list_url:
                        continue
                        
                    # Tenta voltar via histórico (mais rápido e mantém estado)
                    page.go_back(timeout=10000, wait_until='domcontentloaded')
                    
                    # Verifica se voltou mesmo
                    try:
                         page.wait_for_selector('table.table tbody tr[data-chave]', timeout=5000)
                    except:
                         # Se não voltou, força URL
                         logger.warning("Go back falhou, forçando URL da listagem...")
                         page.goto(current_list_url, wait_until='networkidle')
                         
                except Exception as e:
                    logger.error(f"CRÍTICO: Falha ao voltar para listagem: {e}")
                    # Última tentativa de salvação
                    page.goto(current_list_url, wait_until='networkidle')
        
        return notes
        
    except PlaywrightTimeout:
        logger.warning("Timeout aguardando tabela de notas - pode não haver notas nesta página")
        return []
    except Exception as e:
        logger.error(f"Erro ao extrair notas da página: {e}")
        return []


def open_note_detail(page: Page, note_info: Dict, retry_count: int = 0) -> bool:
    """
    Abre o detalhe de uma nota específica.
    Retorna True se bem-sucedido.
    """
    try:
        # Navega diretamente para a URL da nota
        visualizar_url = note_info.get('visualizar_url')
        
        if not visualizar_url:
            logger.warning(f"URL de visualização não encontrada")
            return False
        
        # Se for URL relativa, completa com base URL
        if visualizar_url.startswith('/'):
            # Remove /EmissorNacional se já estiver na URL relativa
            if visualizar_url.startswith('/EmissorNacional'):
                visualizar_url = 'https://www.nfse.gov.br' + visualizar_url
            else:
                visualizar_url = Config.BASE_URL + visualizar_url
        
        logger.debug(f"Abrindo URL: {visualizar_url}")
        page.goto(visualizar_url, wait_until="domcontentloaded", timeout=10000)
        time.sleep(1.5)
        
        # Verifica se carregou corretamente (verificação mais específica)
        page_content = page.content()
        
        # Verifica se é página de erro do servidor
        if "server error" in page_content.lower() or "404" in page_content:
            logger.warning(f"Página de erro 404 - URL: {visualizar_url}")
            # Salva HTML para debug
            with open('erro_404_debug.html', 'w', encoding='utf-8') as f:
                f.write(page_content)
            return False
        
        # Verifica se tem conteúdo de nota (painel de identificação)
        if 'Identificação da NFS-e' in page_content or 'panel-title' in page_content:
            return True
        else:
            logger.warning(f"Página sem conteúdo de nota")
            return False
        
    except Exception as e:
        if retry_count < Config.MAX_RETRIES:
            logger.warning(f"Erro ao abrir nota, tentativa {retry_count + 1}/{Config.MAX_RETRIES}: {e}")
            time.sleep(2)
            return open_note_detail(page, note_info, retry_count + 1)
        else:
            logger.error(f"Falha ao abrir nota após {Config.MAX_RETRIES} tentativas: {e}")
            return False


def close_note_detail(page: Page):
    """Fecha o detalhe da nota e volta para a listagem."""
    try:
        # Tenta fechar modal se existir
        close_selectors = [
            'button.close',
            '.modal-header .close',
            'button[aria-label="Close"]',
            '[data-dismiss="modal"]'
        ]
        
        for selector in close_selectors:
            close_button = page.query_selector(selector)
            if close_button:
                close_button.click()
                time.sleep(0.5)
                return
        
        # Se não for modal, pode ser nova página - volta
        page.go_back()
        time.sleep(1)
        
    except Exception as e:
        logger.warning(f"Erro ao fechar detalhe da nota: {e}")


def has_next_page(page: Page) -> bool:
    """Verifica se existe próxima página na paginação."""
    
    # Busca o link "Próxima" que NÃO está disabled
    # No HTML real: <li><a href="/EmissorNacional/Notas/Emitidas?pg=2">...</a></li>
    
    # Verifica se tem botão de próxima página ativo
    next_links = page.query_selector_all('.pagination li:not(.disabled) a[href*="?pg="]')
    
    for link in next_links:
        # Verifica se o ícone é o de "próxima" (fa-angle-right)
        icon = link.query_selector('i.fa-angle-right')
        if icon:
            return True
    
    return False


def go_to_next_page(page: Page) -> bool:
    """Navega para a próxima página. Retorna True se bem-sucedido."""
    
    # Busca o link com ícone fa-angle-right (próxima página)
    next_links = page.query_selector_all('.pagination li:not(.disabled) a[href*="?pg="]')
    
    for link in next_links:
        # Verifica se o ícone é o de "próxima" (fa-angle-right, não double)
        icon = link.query_selector('i.fa-angle-right:not(.fa-angle-double-right)')
        if icon:
            try:
                # Extrai href e navega diretamente
                href = link.get_attribute('href')
                if not href:
                    return False
                    
                full_url = href
                if not href.startswith('http'):
                    full_url = Config.BASE_URL + href if href.startswith('/') else f"{Config.BASE_URL}/{href}"
                    
                logger.info(f"Navegando para próxima página: {full_url}")
                page.goto(full_url, timeout=Config.TIMEOUT, wait_until='networkidle')
                time.sleep(1) # Estabilidade extra
                return True
                
            except Exception as e:
                logger.warning(f"Erro ao navegar para próxima página: {e}")
                return False
    
    return False


def download_note_files(page: Page, note_data: Dict, base_dir: str, note_type: str = "emitidas"):
    """
    Baixa os arquivos XML e PDF da nota.
    Salva em: base_dir/{ano}/{mes}/{tipo}/
    Nome: {ano}-{mes}-{dia}_NFSe_{numero}.{ext}
    
    Args:
        page: Página do Playwright
        note_data: Dicionário com dados da nota
        base_dir: Diretório base para downloads
        note_type: "emitidas" ou "recebidas"
    """
    if not note_data.get('numero_dps'):
        return

    try:
        # Prepara diretório de destino
        # Usa data de emissão para organizar pastas: DD/MM/YYYY
        data_emissao = note_data.get('data_emissao', '').split(' ')[0]
        if len(data_emissao) == 10:
            dia, mes, ano = data_emissao.split('/')
        else:
            # Fallback para data atual se não conseguir extrair
            now = datetime.now()
            dia, mes, ano = now.strftime('%d'), now.strftime('%m'), now.strftime('%Y')

        # Sanitiza CNPJ (remove pontuação)
        cnpj_limpo = re.sub(r'[^0-9]', '', Config.NFSE_USER)
        
        # Estrutura: downloads/CNPJ/ANO/MES/tipo/
        target_dir = os.path.join(base_dir, cnpj_limpo, ano, mes, note_type)
        os.makedirs(target_dir, exist_ok=True)

        # Prefixo do arquivo
        file_prefix = f"{ano}-{mes}-{dia}_NFSe_{note_data['numero_dps']}"
        
        # Adiciona sufixo se cancelada ou substituida
        status_note = str(note_data.get('situacao', '')).upper()
        if status_note == 'CANCELADA':
            file_prefix += "_CANCELADA"
        elif status_note == 'SUBSTITUIDA':
            file_prefix += "_SUBSTITUIDA"

        # --- Download XML (condicional) ---
        if Config.DOWNLOAD_XML:
            try:
                with page.expect_download(timeout=10000) as download_info:
                    # Botão XML
                    btn_xml = page.query_selector('a[data-original-title="Download XML"]')
                    if btn_xml:
                        btn_xml.click()
                        download = download_info.value
                        
                        target_path = os.path.join(target_dir, f"{file_prefix}.xml")
                        download.save_as(target_path)
                        logger.info(f"XML salvo: {target_path}")
                    else:
                        logger.warning("Botão Download XML não encontrado")
            except Exception as e:
                logger.error(f"Erro ao baixar XML da nota {note_data['numero_dps']}: {e}")

        # --- Download PDF (DANFSe) (condicional) ---
        if Config.DOWNLOAD_PDF:
            try:
                with page.expect_download(timeout=10000) as download_info:
                    # Botão PDF
                    btn_pdf = page.query_selector('a[data-original-title="Download DANFSe"]')
                    if btn_pdf:
                        btn_pdf.click()
                        download = download_info.value
                        
                        target_path = os.path.join(target_dir, f"{file_prefix}.pdf")
                        download.save_as(target_path)
                        logger.info(f"PDF salvo: {target_path}")
                    else:
                        logger.warning("Botão Download PDF não encontrado")
            except Exception as e:
                logger.error(f"Erro ao baixar PDF da nota {note_data['numero_dps']}: {e}")

    except Exception as e:
        logger.error(f"Erro geral no download de arquivos: {e}")




def collect_notes(page: Page, note_type: str = "emitidas") -> List[Dict]:
    """
    Função principal que orquestra a coleta de notas.
    
    Args:
        page: Página do Playwright (já autenticado)
        note_type: "emitidas" ou "recebidas"
    
    Returns:
        Lista de dicionários com dados das notas
    """
    logger.info(f"=" * 60)
    logger.info(f"INICIANDO COLETA DE NOTAS {note_type.upper()}")
    logger.info(f"=" * 60)
    
    all_notes = []
    
    try:
        # Navega para página de consulta
        navigate_to_query_page(page, note_type)
        
        # Preenche filtros
        fill_date_filters(page)
        
        # Coleta notas de todas as páginas
        page_num = 1
        while True:
            logger.info(f"Processando página {page_num}...")
            
            # Extrai notas da página atual
            notes = get_notes_from_current_page(page, note_type)
            
            if notes:
                all_notes.extend(notes)
                logger.info(f"✅ {len(notes)} notas coletadas na página {page_num}")
            else:
                logger.info(f"Nenhuma nota encontrada na página {page_num}")
            
            # Verifica se há próxima página
            if not go_to_next_page(page):
                logger.info("Última página alcançada")
                break
            
            page_num += 1
            time.sleep(Config.DELAY_BETWEEN_NOTES)
        
        logger.info(f"=" * 60)
        logger.info(f"COLETA FINALIZADA - {len(all_notes)} notas {note_type}")
        logger.info(f"=" * 60)
        
        return all_notes
        
    except Exception as e:
        logger.error(f"Erro durante coleta de notas {note_type}: {e}")
        raise
