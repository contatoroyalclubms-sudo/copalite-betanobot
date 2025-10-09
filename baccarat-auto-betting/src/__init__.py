"""
🤖 Sistema de Automação Baccarat - Módulo Principal
===============================================

Sistema completo de automação para apostas em Baccarat com:
- Análise avançada de padrões
- Gestão Kelly Criterion  
- Automação web inteligente
- Proteções de risco integradas

Módulos Principais:
------------------
- auto_betting_system: Sistema principal de orquestração
- pattern_analyzer: Análise de padrões e predições
- kelly_manager: Gestão de bankroll e risco
- selector_discovery: Descoberta automática de seletores CSS

Versão: 1.0
Powered by MCP (Model Context Protocol)
"""

__version__ = "1.0.0"
__author__ = "Baccarat Automation System"
__description__ = "Sistema completo de automação para Baccarat"

# Importações principais para facilitar uso
from .auto_betting_system import AutoBettingSystem
from .pattern_analyzer import PatternAnalyzer, GameResult, PatternType
from .kelly_manager import KellyManager, RiskLevel
from .selector_discovery import SelectorDiscovery

__all__ = [
    'AutoBettingSystem',
    'PatternAnalyzer', 
    'GameResult',
    'PatternType',
    'KellyManager',
    'RiskLevel', 
    'SelectorDiscovery'
]
