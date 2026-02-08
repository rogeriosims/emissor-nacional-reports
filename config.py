"""
Módulo de configuração do exportador de NFSe.
Carrega variáveis de ambiente e define constantes do sistema.
"""
import os
from dotenv import load_dotenv

# Carrega variáveis do arquivo .env
load_dotenv()


class Config:
    """Configurações do sistema"""
    
    # Credenciais
    NFSE_USER = os.getenv("NFSE_USER")
    NFSE_PASSWORD = os.getenv("NFSE_PASSWORD")
    
    # Período de busca
    START_DATE = os.getenv("DATA_INICIO", "2026-01-01")
    END_DATE = os.getenv("DATA_FIM", "2026-01-31")
    
    # Tipos de Nota para Extrair (por padrão, ambos)
    DOWNLOAD_EMITIDAS = os.getenv("DOWNLOAD_EMITIDAS", "true").lower() == "true"
    DOWNLOAD_RECEBIDAS = os.getenv("DOWNLOAD_RECEBIDAS", "true").lower() == "true"
    
    # Configurações do navegador
    HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
    TIMEOUT = int(os.getenv("TIMEOUT", "30000"))
    
    # Comportamento
    DELAY_BETWEEN_NOTES = float(os.getenv("DELAY_ENTRE_NOTAS", "1.5"))
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
    
    # Configurações de Download
    DOWNLOAD_BASE_DIR = os.getenv('DOWNLOAD_BASE_DIR', 'downloads')
    DOWNLOAD_XML = os.getenv('DOWNLOAD_XML', 'true').lower() == 'true'
    DOWNLOAD_PDF = os.getenv('DOWNLOAD_PDF', 'true').lower() == 'true'
    
    # URLs
    BASE_URL = "https://www.nfse.gov.br/EmissorNacional"
    LOGIN_URL = f"{BASE_URL}/login"
    QUERY_URL_EMITIDAS = f"{BASE_URL}/Notas/Emitidas"
    QUERY_URL_RECEBIDAS = f"{BASE_URL}/Notas/Recebidas"
    
    @classmethod
    def validate(cls):
        """Valida se as configurações obrigatórias estão presentes"""
        errors = []
        
        if not cls.NFSE_USER:
            errors.append("NFSE_USER não configurado")
        
        if not cls.NFSE_PASSWORD:
            errors.append("NFSE_PASSWORD não configurado")
        
        if not cls.DOWNLOAD_EMITIDAS and not cls.DOWNLOAD_RECEBIDAS:
            errors.append("Pelo menos um tipo de nota deve estar habilitado (DOWNLOAD_EMITIDAS ou DOWNLOAD_RECEBIDAS)")
        
        if errors:
            raise ValueError(f"Configuração inválida: {', '.join(errors)}")
        
        return True
