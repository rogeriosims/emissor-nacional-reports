#!/usr/bin/env python3
"""
Exportador de NFSe do Emissor Nacional.
Script principal que orquestra todo o processo de extração.
Suporta extração de notas EMITIDAS e/ou RECEBIDAS.
"""
import logging
import sys
from datetime import datetime
from config import Config
from auth import AuthManager
from scraper import collect_notes
from excel import generate_excel, generate_csv


# Configuração de logging
def setup_logging():
    """Configura o sistema de logging"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Cria handler para arquivo
    log_filename = f"nfse_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    file_handler = logging.FileHandler(log_filename, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(log_format))
    
    # Cria handler para console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter('%(levelname)s - %(message)s'))
    
    # Configura logger raiz
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    return log_filename


def print_banner():
    """Exibe banner inicial"""
    banner = """
===========================================================
           Exportador de NFSe - Emissor Nacional           
===========================================================
    """
    print(banner)


def print_summary(notes_emitidas: int, notes_recebidas: int, excel_files: list, elapsed_time: float):
    """Exibe resumo da execução"""
    total = notes_emitidas + notes_recebidas
    files_str = "\n   ".join(excel_files) if excel_files else "Nenhum"
    
    summary = f"""
===========================================================
                    RESUMO DA EXECUÇÃO                     
===========================================================
   Notas EMITIDAS:  {notes_emitidas}
   Notas RECEBIDAS: {notes_recebidas}
   TOTAL:           {total}
   
   Arquivos gerados:
   {files_str}
   
   Tempo decorrido: {elapsed_time:.2f}s
===========================================================
    """
    print(summary)


def main():
    """Função principal"""
    
    # Setup
    print_banner()
    log_filename = setup_logging()
    logger = logging.getLogger(__name__)
    
    start_time = datetime.now()
    auth_manager = None
    
    try:
        logger.info("=" * 60)
        logger.info("INICIANDO EXPORTAÇÃO DE NFSe")
        logger.info("=" * 60)
        
        # Valida configurações
        logger.info("Validando configurações...")
        Config.validate()
        
        # Exibe configuração
        tipos_habilitados = []
        if Config.DOWNLOAD_EMITIDAS:
            tipos_habilitados.append("EMITIDAS")
        if Config.DOWNLOAD_RECEBIDAS:
            tipos_habilitados.append("RECEBIDAS")
        
        start_br = datetime.strptime(Config.START_DATE, "%Y-%m-%d").strftime("%d/%m/%Y")
        end_br = datetime.strptime(Config.END_DATE, "%Y-%m-%d").strftime("%d/%m/%Y")
        
        logger.info(f"Tipos habilitados: {', '.join(tipos_habilitados)}")
        logger.info(f"Período: {start_br} até {end_br}")
        logger.info(f"Usuário: {Config.NFSE_USER}")
        logger.info(f"Log salvo em: {log_filename}")
        
        # Autenticação
        logger.info("-" * 60)
        logger.info("ETAPA 1: Autenticação")
        logger.info("-" * 60)
        
        auth_manager = AuthManager()
        page = auth_manager.do_login()
        
        # Coleta de notas
        logger.info("-" * 60)
        logger.info("ETAPA 2: Coleta de Notas")
        logger.info("-" * 60)
        
        all_notes_emitidas = []
        all_notes_recebidas = []
        excel_files = []
        
        # Coleta notas EMITIDAS
        if Config.DOWNLOAD_EMITIDAS:
            logger.info("📤 Coletando notas EMITIDAS...")
            notes_emitidas = collect_notes(page, note_type="emitidas")
            all_notes_emitidas = notes_emitidas
            logger.info(f"✅ {len(notes_emitidas)} notas emitidas coletadas")
        
        # Coleta notas RECEBIDAS
        if Config.DOWNLOAD_RECEBIDAS:
            logger.info("📥 Coletando notas RECEBIDAS...")
            notes_recebidas = collect_notes(page, note_type="recebidas")
            all_notes_recebidas = notes_recebidas
            logger.info(f"✅ {len(notes_recebidas)} notas recebidas coletadas")
        
        total_notes = len(all_notes_emitidas) + len(all_notes_recebidas)
        
        if total_notes == 0:
            logger.warning("Nenhuma nota foi coletada!")
            print("\nAVISO: Nenhuma nota encontrada no período especificado.")
            return 1
        
        # Geração de relatórios
        logger.info("-" * 60)
        logger.info("ETAPA 3: Geração de Relatórios")
        logger.info("-" * 60)
        
        if all_notes_emitidas:
            # Prepara diretório de destino: downloads/CNPJ/ANO/MES/
            try:
                 import re
                 import os
                 cnpj_limpo = re.sub(r'[^0-9]', '', Config.NFSE_USER)
                 date_obj = datetime.strptime(Config.START_DATE, "%Y-%m-%d")
                 ano = date_obj.strftime("%Y")
                 mes = date_obj.strftime("%m")
                 
                 base_report_dir = os.path.join("downloads", cnpj_limpo, ano, mes)
            except Exception as e:
                 logger.warning(f"Erro ao definir diretório de relatório: {e}")
                 base_report_dir = None
            
            excel_emitidas = generate_excel(all_notes_emitidas, note_type="emitidas", output_dir=base_report_dir)
            excel_files.append(excel_emitidas)
            logger.info(f"📊 Relatório emitidas: {excel_emitidas}")
        
        if all_notes_recebidas:
            # Reutiliza o diretório se já calculado, senão recalcula (caso emitidas esteja vazio)
            if 'base_report_dir' not in locals():
                try:
                     import re
                     import os
                     cnpj_limpo = re.sub(r'[^0-9]', '', Config.NFSE_USER)
                     date_obj = datetime.strptime(Config.START_DATE, "%Y-%m-%d")
                     ano = date_obj.strftime("%Y")
                     mes = date_obj.strftime("%m")
                     base_report_dir = os.path.join("downloads", cnpj_limpo, ano, mes)
                except:
                     base_report_dir = None
            
            excel_recebidas = generate_excel(all_notes_recebidas, note_type="recebidas", output_dir=base_report_dir)
            excel_files.append(excel_recebidas)
            logger.info(f"📊 Relatório recebidas: {excel_recebidas}")
        
        # Finalização
        elapsed_time = (datetime.now() - start_time).total_seconds()
        
        logger.info("=" * 60)
        logger.info("EXPORTAÇÃO CONCLUÍDA COM SUCESSO")
        logger.info("=" * 60)
        
        print_summary(len(all_notes_emitidas), len(all_notes_recebidas), excel_files, elapsed_time)
        
        print(f"\n✅ Exportação concluída com sucesso!")
        for f in excel_files:
            print(f"   📄 {f}")
        print(f"   📋 Log: {log_filename}\n")
        
        return 0
        
    except KeyboardInterrupt:
        logger.warning("Execução interrompida pelo usuário")
        print("\nExecução cancelada pel usuário.")
        return 130
        
    except Exception as e:
        logger.error(f"Erro durante execução: {str(e)}", exc_info=True)
        print(f"\nErro: {str(e)}")
        print(f"Verifique o log para mais detalhes: {log_filename}\n")
        return 1
        
    finally:
        # Cleanup
        if auth_manager:
            try:
                logger.info("Fechando navegador...")
                auth_manager.close()
            except Exception as e:
                logger.warning(f"Erro ao fechar navegador: {e}")


if __name__ == "__main__":
    sys.exit(main())
