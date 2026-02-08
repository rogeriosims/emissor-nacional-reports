"""
Módulo de geração de relatórios Excel.
Exporta os dados coletados para arquivo .xlsx formatado.
"""
import logging
from datetime import datetime
from typing import List, Dict
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from config import Config

logger = logging.getLogger(__name__)


import os

def generate_excel(notes: List[Dict], note_type: str = "emitidas", output_dir: str = None) -> str:
    """
    Gera um arquivo Excel com as notas coletadas.
    
    Args:
        notes: Lista de dicionários com dados das notas
        note_type: "emitidas" ou "recebidas"
        output_dir: Diretório onde o arquivo será salvo (opcional)
    
    Returns:
        Caminho do arquivo gerado
    """
    if not notes:
        raise ValueError("Lista de notas está vazia")
    
    logger.info(f"Gerando relatório Excel com {len(notes)} notas {note_type}...")
    
    #Capitaliza tipo para nomenclatura
    note_type_cap = note_type.capitalize()  # 'Emitidas' ou 'Recebidas'
    
    # Cria um DataFrame do pandas
    df = pd.DataFrame(notes)
    
    # Reordena colunas para destacar 'situacao'
    cols = list(df.columns)
    if 'situacao' in cols:
        cols.remove('situacao')
        # Insere após data_emissao (índice 4 aprox) ou no início
        cols.insert(3, 'situacao')
        df = df[cols]
    
    # Gera nome do arquivo com timestamp e tipo
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"NFSe_{note_type_cap}_Report_{timestamp}.xlsx"
    
    # Se diretório de saída foi, ajusta caminho completo
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
    else:
        filepath = filename
    
    # Cria o arquivo Excel
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        # Nome da sheet (limite de 31 caracteres)
        sheet_title = f'NFSe {note_type_cap}'[:31]
        df.to_excel(writer, index=False, sheet_name=sheet_title)
        
        # Acessa a planilha
        worksheet = writer.sheets[sheet_title]
        
        # Estilos para cancelamento
        fill_cancelada = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
        font_cancelada = Font(color="9C0006")
        
        # Estilos para substituição
        fill_substituida = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
        font_substituida = Font(color="9C5700")
        
        # Identifica índice da coluna 'situacao' (1-based)
        idx_situacao = -1
        for i, col_name in enumerate(df.columns):
            if col_name == 'situacao':
                idx_situacao = i + 1
                break
        
        # Formata o cabeçalho
        for cell in worksheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # Itera sobre os dados para aplicar formatação condicional
        for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row):
            # Verifica status
            status_val = ""
            if idx_situacao != -1:
                cell_val = row[idx_situacao-1].value
                status_val = str(cell_val).upper() if cell_val else ""
            
            # Aplica estilos
            if "CANCELADA" in status_val:
                for cell in row:
                    cell.fill = fill_cancelada
                    cell.font = font_cancelada
            elif "SUBSTITUIDA" in status_val:
                for cell in row:
                    cell.fill = fill_substituida
                    cell.font = font_substituida
        
        # Ajusta largura das colunas
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Adiciona filtros automáticos
        worksheet.auto_filter.ref = worksheet.dimensions
    
    logger.info(f"✅ Relatório Excel gerado: {filepath}")
    return filepath


def generate_csv(notes: List[Dict], note_type: str = "emitidas") -> str:
    """
    Gera arquivo CSV com os dados das notas fiscais.
    
    Args:
        notes: Lista de dicionários com dados das notas
        note_type: "emitidas" ou "recebidas"
    
    Returns:
        Caminho do arquivo gerado
    """
    if not notes:
        raise ValueError("Lista de notas vazia")
    
    logger.info(f"Gerando CSV com {len(notes)} notas {note_type}...")
    
    # Define tipo de nota para nomenclatura
    note_type_cap = note_type.capitalize()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"NFSe_{note_type_cap}_Report_{timestamp}.csv"
    
    try:
        df = pd.DataFrame(notes)
        df.to_csv(filename, index=False, encoding='utf-8-sig', sep=';')
        
        logger.info(f"✅ CSV gerado: {filename}")
        return filename
        
    except Exception as e:
        logger.error(f"Erro ao gerar CSV: {e}")
        raise
