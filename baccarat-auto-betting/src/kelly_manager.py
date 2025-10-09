"""
💰 KELLY MANAGER SYSTEM
Sistema avançado de gestão de bankroll usando Kelly Criterion
Implementa proteções de risco, stop-loss e take-profit
"""

import logging
import json
from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
import numpy as np
from enum import Enum

class RiskLevel(Enum):
    """Níveis de risco para gestão"""
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"

@dataclass
class BettingSession:
    """Representa uma sessão de apostas"""
    session_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    initial_bankroll: float = 0.0
    current_bankroll: float = 0.0
    total_bets: int = 0
    winning_bets: int = 0
    losing_bets: int = 0
    total_wagered: float = 0.0
    net_profit: float = 0.0
    max_drawdown: float = 0.0
    peak_bankroll: float = 0.0

@dataclass
class BetRecord:
    """Registro de uma aposta individual"""
    bet_id: str
    timestamp: datetime
    bet_type: str  # "banker", "player", "tie"
    amount: float
    odds: float
    result: str  # "win", "loss", "push"
    profit_loss: float
    bankroll_before: float
    bankroll_after: float
    kelly_fraction: float
    confidence: float
    session_id: str

class KellyManager:
    """Gerenciador avançado de bankroll usando Kelly Criterion"""
    
    def __init__(self, initial_bankroll: float, config: Dict = None):
        self.initial_bankroll = initial_bankroll
        self.current_bankroll = initial_bankroll
        self.config = self._load_config(config)
        self.logger = self._setup_logging()
        
        # Sessão atual
        self.current_session: Optional[BettingSession] = None
        self.bet_history: List[BetRecord] = []
        
        # Métricas de risco
        self.peak_bankroll = initial_bankroll
        self.current_drawdown = 0.0
        self.max_drawdown = 0.0
        
        # Limites de proteção
        self.daily_loss_limit = self.config.get('daily_loss_limit', 200.0)
        self.max_drawdown_percent = self.config.get('max_drawdown_percent', 15.0)
        self.min_bankroll_percent = self.config.get('min_bankroll_percent', 50.0)
        
        # Configurações Kelly
        self.kelly_fraction = self.config.get('kelly_fraction', 0.25)
        self.min_bet = self.config.get('min_bet', 1.0)
        self.max_bet = self.config.get('max_bet', 100.0)
        
        # Estado de proteção
        self.is_protected = False
        self.protection_reason = ""
        
        self.logger.info(f"💰 Kelly Manager inicializado: Bankroll ${self.initial_bankroll}")
    
    def _load_config(self, config: Dict = None) -> Dict:
        """Carrega configuração do sistema"""
        default_config = {
            'daily_loss_limit': 200.0,
            'max_drawdown_percent': 15.0,
            'min_bankroll_percent': 50.0,
            'kelly_fraction': 0.25,
            'min_bet': 1.0,
            'max_bet': 100.0,
            'risk_level': 'moderate',
            'house_edge': {
                'banker': 0.0106,  # 1.06% house edge
                'player': 0.0124,  # 1.24% house edge  
                'tie': 0.1436     # 14.36% house edge
            },
            'odds': {
                'banker': 1.95,   # Payout após comissão
                'player': 2.00,   # Payout 1:1
                'tie': 9.00      # Payout 8:1
            }
        }
        
        if config:
            default_config.update(config)
        
        return default_config
    
    def _setup_logging(self) -> logging.Logger:
        """Configura sistema de logging"""
        logger = logging.getLogger("KellyManager")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            # Console handler
            console_handler = logging.StreamHandler()
            console_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(console_formatter)
            logger.addHandler(console_handler)
            
            # File handler
            log_dir = Path("logs")
            log_dir.mkdir(exist_ok=True)
            
            file_handler = logging.FileHandler(
                log_dir / f"kelly_manager_{datetime.now().strftime('%Y%m%d')}.log"
            )
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)
        
        return logger
    
    def start_session(self, session_id: str = None) -> str:
        """Inicia nova sessão de apostas"""
        if session_id is None:
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.current_session = BettingSession(
            session_id=session_id,
            start_time=datetime.now(),
            initial_bankroll=self.current_bankroll,
            current_bankroll=self.current_bankroll,
            peak_bankroll=self.current_bankroll
        )
        
        self.peak_bankroll = self.current_bankroll
        self.current_drawdown = 0.0
        
        self.logger.info(f"🎯 Sessão iniciada: {session_id} - Bankroll: ${self.current_bankroll}")
        return session_id
    
    def calculate_bet_size(self, bet_type: str, confidence: float, 
                          expected_odds: float = None) -> Tuple[float, Dict]:
        """Calcula tamanho ideal da aposta usando Kelly Criterion"""
        
        # Verificar proteções
        if self.is_protected:
            return 0.0, {"status": "protected", "reason": self.protection_reason}
        
        # Usar odds padrão se não especificado
        if expected_odds is None:
            expected_odds = self.config['odds'].get(bet_type, 2.0)
        
        # Calcular edge ajustado pela house edge
        house_edge = self.config['house_edge'].get(bet_type, 0.015)
        theoretical_edge = confidence - 0.5  # Edge baseado na confiança
        adjusted_edge = theoretical_edge - house_edge
        
        # Kelly Criterion: f = (bp - q) / b
        # onde b = odds - 1, p = probabilidade de ganhar, q = 1 - p
        if adjusted_edge <= 0:
            return 0.0, {
                "status": "no_edge", 
                "edge": adjusted_edge,
                "house_edge": house_edge,
                "theoretical_edge": theoretical_edge
            }
        
        b = expected_odds - 1
        p = 0.5 + adjusted_edge
        q = 1 - p
        
        # Fórmula Kelly
        kelly_fraction = (b * p - q) / b
        
        # Aplicar limitador de Kelly
        kelly_fraction = min(kelly_fraction, self.kelly_fraction)
        
        # Calcular tamanho da aposta
        bet_size = self.current_bankroll * kelly_fraction
        
        # Aplicar limites mín/máx
        bet_size = max(bet_size, self.min_bet)
        bet_size = min(bet_size, self.max_bet)
        bet_size = min(bet_size, self.current_bankroll * 0.1)  # Máximo 10% do bankroll
        
        # Arredondar para centavos
        bet_size = round(bet_size, 2)
        
        return bet_size, {
            "status": "calculated",
            "kelly_fraction": kelly_fraction,
            "edge": adjusted_edge,
            "probability": p,
            "odds": expected_odds,
            "house_edge": house_edge,
            "confidence": confidence
        }
    
    def place_bet(self, bet_type: str, amount: float, odds: float, 
                  confidence: float) -> str:
        """Registra uma nova aposta"""
        
        if not self.current_session:
            raise ValueError("Nenhuma sessão ativa. Inicie uma sessão primeiro.")
        
        if amount > self.current_bankroll:
            raise ValueError(f"Aposta ${amount} excede bankroll disponível ${self.current_bankroll}")
        
        bet_id = f"bet_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]}"
        
        # Calcular Kelly fraction para esta aposta
        _, kelly_info = self.calculate_bet_size(bet_type, confidence, odds)
        kelly_fraction = kelly_info.get('kelly_fraction', 0.0)
        
        # Criar registro da aposta
        bet_record = BetRecord(
            bet_id=bet_id,
            timestamp=datetime.now(),
            bet_type=bet_type,
            amount=amount,
            odds=odds,
            result="pending",
            profit_loss=0.0,
            bankroll_before=self.current_bankroll,
            bankroll_after=self.current_bankroll,  # Será atualizado quando resolver
            kelly_fraction=kelly_fraction,
            confidence=confidence,
            session_id=self.current_session.session_id
        )
        
        self.bet_history.append(bet_record)
        
        # Atualizar estatísticas da sessão
        self.current_session.total_bets += 1
        self.current_session.total_wagered += amount
        
        self.logger.info(f"🎲 Aposta registrada: {bet_id} - {bet_type} ${amount} @ {odds}")
        return bet_id
    
    def resolve_bet(self, bet_id: str, result: str) -> Dict:
        """Resolve uma aposta e atualiza o bankroll"""
        
        # Encontrar a aposta
        bet_record = None
        for bet in self.bet_history:
            if bet.bet_id == bet_id:
                bet_record = bet
                break
        
        if not bet_record:
            raise ValueError(f"Aposta {bet_id} não encontrada")
        
        if bet_record.result != "pending":
            raise ValueError(f"Aposta {bet_id} já foi resolvida")
        
        # Calcular lucro/perda
        if result == "win":
            profit = bet_record.amount * (bet_record.odds - 1)
            self.current_session.winning_bets += 1
        elif result == "loss":
            profit = -bet_record.amount
            self.current_session.losing_bets += 1
        elif result == "push":
            profit = 0.0
        else:
            raise ValueError(f"Resultado inválido: {result}")
        
        # Atualizar bankroll
        self.current_bankroll += profit
        
        # Atualizar registro da aposta
        bet_record.result = result
        bet_record.profit_loss = profit
        bet_record.bankroll_after = self.current_bankroll
        
        # Atualizar métricas de sessão
        self.current_session.current_bankroll = self.current_bankroll
        self.current_session.net_profit += profit
        
        # Atualizar métricas de drawdown
        if self.current_bankroll > self.peak_bankroll:
            self.peak_bankroll = self.current_bankroll
            self.current_session.peak_bankroll = self.peak_bankroll
            self.current_drawdown = 0.0
        else:
            self.current_drawdown = (self.peak_bankroll - self.current_bankroll) / self.peak_bankroll * 100
            self.max_drawdown = max(self.max_drawdown, self.current_drawdown)
            self.current_session.max_drawdown = self.max_drawdown
        
        # Verificar proteções após resolução
        self._check_protections()
        
        self.logger.info(f"✅ Aposta resolvida: {bet_id} - {result} - P&L: ${profit:.2f} - Bankroll: ${self.current_bankroll:.2f}")
        
        return {
            "bet_id": bet_id,
            "result": result,
            "profit_loss": profit,
            "new_bankroll": self.current_bankroll,
            "drawdown": self.current_drawdown,
            "protected": self.is_protected
        }
    
    def _check_protections(self) -> None:
        """Verifica se alguma proteção deve ser ativada"""
        
        # Reset proteção se não aplicável
        self.is_protected = False
        self.protection_reason = ""
        
        # Verificar perda diária
        if self.current_session:
            daily_loss = self.current_session.initial_bankroll - self.current_bankroll
            if daily_loss >= self.daily_loss_limit:
                self.is_protected = True
                self.protection_reason = f"Limite de perda diária atingido: ${daily_loss:.2f}"
                self.logger.warning(f"🚫 {self.protection_reason}")
                return
        
        # Verificar drawdown máximo
        if self.current_drawdown >= self.max_drawdown_percent:
            self.is_protected = True
            self.protection_reason = f"Drawdown máximo atingido: {self.current_drawdown:.1f}%"
            self.logger.warning(f"🚫 {self.protection_reason}")
            return
        
        # Verificar bankroll mínimo
        min_bankroll = self.initial_bankroll * (self.min_bankroll_percent / 100)
        if self.current_bankroll <= min_bankroll:
            self.is_protected = True
            self.protection_reason = f"Bankroll mínimo atingido: ${self.current_bankroll:.2f}"
            self.logger.warning(f"🚫 {self.protection_reason}")
            return
    
    def end_session(self) -> Dict:
        """Finaliza a sessão atual"""
        if not self.current_session:
            raise ValueError("Nenhuma sessão ativa")
        
        self.current_session.end_time = datetime.now()
        
        # Calcular estatísticas finais
        session_duration = self.current_session.end_time - self.current_session.start_time
        win_rate = 0.0
        if self.current_session.total_bets > 0:
            win_rate = self.current_session.winning_bets / self.current_session.total_bets * 100
        
        session_summary = {
            "session_id": self.current_session.session_id,
            "duration_minutes": session_duration.total_seconds() / 60,
            "total_bets": self.current_session.total_bets,
            "win_rate": win_rate,
            "total_wagered": self.current_session.total_wagered,
            "net_profit": self.current_session.net_profit,
            "roi": (self.current_session.net_profit / self.current_session.initial_bankroll * 100) if self.current_session.initial_bankroll > 0 else 0,
            "max_drawdown": self.current_session.max_drawdown,
            "final_bankroll": self.current_bankroll
        }
        
        # Salvar sessão
        self._save_session()
        
        self.logger.info(f"🏁 Sessão finalizada: {self.current_session.session_id}")
        self.logger.info(f"   Resultado: ${self.current_session.net_profit:.2f} ({session_summary['roi']:.1f}% ROI)")
        
        self.current_session = None
        
        return session_summary
    
    def get_performance_metrics(self) -> Dict:
        """Retorna métricas de performance detalhadas"""
        
        if not self.bet_history:
            return {"status": "no_data"}
        
        # Métricas gerais
        total_bets = len(self.bet_history)
        winning_bets = len([b for b in self.bet_history if b.result == "win"])
        losing_bets = len([b for b in self.bet_history if b.result == "loss"])
        push_bets = len([b for b in self.bet_history if b.result == "push"])
        
        win_rate = (winning_bets / total_bets * 100) if total_bets > 0 else 0
        
        total_profit = sum([b.profit_loss for b in self.bet_history])
        total_wagered = sum([b.amount for b in self.bet_history])
        
        roi = (total_profit / self.initial_bankroll * 100) if self.initial_bankroll > 0 else 0
        
        # Métricas por tipo de aposta
        bet_types = {}
        for bet in self.bet_history:
            if bet.bet_type not in bet_types:
                bet_types[bet.bet_type] = {
                    'count': 0, 'wins': 0, 'losses': 0, 
                    'profit': 0.0, 'wagered': 0.0
                }
            
            bt = bet_types[bet.bet_type]
            bt['count'] += 1
            bt['wagered'] += bet.amount
            bt['profit'] += bet.profit_loss
            
            if bet.result == 'win':
                bt['wins'] += 1
            elif bet.result == 'loss':
                bt['losses'] += 1
        
        # Calcular win rate por tipo
        for bt_name, bt_data in bet_types.items():
            if bt_data['count'] > 0:
                bt_data['win_rate'] = bt_data['wins'] / bt_data['count'] * 100
                bt_data['roi'] = bt_data['profit'] / bt_data['wagered'] * 100 if bt_data['wagered'] > 0 else 0
        
        # Streak atual
        current_streak = 0
        streak_type = "none"
        if self.bet_history:
            last_result = None
            for bet in reversed(self.bet_history):
                if bet.result in ["win", "loss"]:
                    if last_result is None:
                        last_result = bet.result
                        current_streak = 1
                        streak_type = "winning" if bet.result == "win" else "losing"
                    elif bet.result == last_result:
                        current_streak += 1
                    else:
                        break
        
        return {
            "bankroll": {
                "initial": self.initial_bankroll,
                "current": self.current_bankroll,
                "peak": self.peak_bankroll,
                "total_profit": total_profit,
                "roi_percent": roi
            },
            "betting": {
                "total_bets": total_bets,
                "winning_bets": winning_bets,
                "losing_bets": losing_bets,
                "push_bets": push_bets,
                "win_rate": win_rate,
                "total_wagered": total_wagered,
                "average_bet": total_wagered / total_bets if total_bets > 0 else 0
            },
            "risk": {
                "current_drawdown": self.current_drawdown,
                "max_drawdown": self.max_drawdown,
                "is_protected": self.is_protected,
                "protection_reason": self.protection_reason
            },
            "streaks": {
                "current_streak": current_streak,
                "streak_type": streak_type
            },
            "by_bet_type": bet_types,
            "session": {
                "active": self.current_session is not None,
                "session_id": self.current_session.session_id if self.current_session else None
            }
        }
    
    def _save_session(self) -> None:
        """Salva dados da sessão em arquivo"""
        if not self.current_session:
            return
        
        # Preparar dados para salvamento
        session_data = asdict(self.current_session)
        
        # Converter datetime para string
        session_data['start_time'] = self.current_session.start_time.isoformat()
        if self.current_session.end_time:
            session_data['end_time'] = self.current_session.end_time.isoformat()
        
        # Adicionar apostas da sessão
        session_bets = [
            {
                **asdict(bet),
                'timestamp': bet.timestamp.isoformat()
            }
            for bet in self.bet_history 
            if bet.session_id == self.current_session.session_id
        ]
        
        session_data['bets'] = session_bets
        
        # Salvar arquivo
        log_dir = Path("logs/sessions")
        log_dir.mkdir(parents=True, exist_ok=True)
        
        filename = log_dir / f"{self.current_session.session_id}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"💾 Sessão salva: {filename}")
    
    def load_session(self, session_id: str) -> Dict:
        """Carrega dados de uma sessão salva"""
        log_dir = Path("logs/sessions")
        filename = log_dir / f"{session_id}.json"
        
        if not filename.exists():
            raise FileNotFoundError(f"Sessão {session_id} não encontrada")
        
        with open(filename, 'r', encoding='utf-8') as f:
            session_data = json.load(f)
        
        return session_data
    
    def export_performance_report(self, filename: str = None) -> str:
        """Exporta relatório completo de performance"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"logs/kelly_performance_report_{timestamp}.json"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "config": self.config,
            "performance": self.get_performance_metrics(),
            "bet_history": [
                {
                    **asdict(bet),
                    'timestamp': bet.timestamp.isoformat()
                }
                for bet in self.bet_history
            ]
        }
        
        filepath = Path(filename)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"📈 Relatório exportado: {filename}")
        return str(filepath)


# Função de teste standalone
def test_kelly_manager():
    """Testa o Kelly Manager"""
    print("🧪 Testando Kelly Manager...")
    
    # Inicializar com bankroll de $1000
    kelly = KellyManager(1000.0)
    
    # Iniciar sessão
    session_id = kelly.start_session()
    print(f"🎯 Sessão iniciada: {session_id}")
    
    # Simular algumas apostas
    test_bets = [
        ("banker", 0.65, 1.95),  # Alta confiança
        ("player", 0.55, 2.00),  # Baixa confiança  
        ("banker", 0.70, 1.95),  # Muito alta confiança
        ("player", 0.52, 2.00),  # Muito baixa confiança
    ]
    
    for bet_type, confidence, odds in test_bets:
        # Calcular tamanho recomendado
        bet_size, info = kelly.calculate_bet_size(bet_type, confidence, odds)
        print(f"\n💡 Recomendação para {bet_type} (conf: {confidence:.0%}):")
        print(f"   Tamanho: ${bet_size:.2f}")
        print(f"   Kelly fraction: {info.get('kelly_fraction', 0):.3f}")
        print(f"   Edge: {info.get('edge', 0):.3%}")
        
        if bet_size > 0:
            # Fazer a aposta
            bet_id = kelly.place_bet(bet_type, bet_size, odds, confidence)
            
            # Simular resultado (70% win rate para teste)
            import random
            result = "win" if random.random() < 0.7 else "loss"
            resolution = kelly.resolve_bet(bet_id, result)
            
            print(f"   Resultado: {result} - P&L: ${resolution['profit_loss']:.2f}")
    
    # Obter métricas
    metrics = kelly.get_performance_metrics()
    print(f"\n📊 Performance:")
    print(f"   Bankroll atual: ${metrics['bankroll']['current']:.2f}")
    print(f"   ROI: {metrics['bankroll']['roi_percent']:.1f}%")
    print(f"   Win Rate: {metrics['betting']['win_rate']:.1f}%")
    print(f"   Drawdown atual: {metrics['risk']['current_drawdown']:.1f}%")
    
    # Finalizar sessão
    summary = kelly.end_session()
    print(f"\n🏁 Sessão finalizada:")
    print(f"   Apostas: {summary['total_bets']}")
    print(f"   Lucro: ${summary['net_profit']:.2f}")
    print(f"   ROI: {summary['roi']:.1f}%")
    
    # Exportar relatório
    report_file = kelly.export_performance_report()
    print(f"\n💾 Relatório salvo: {report_file}")


if __name__ == "__main__":
    test_kelly_manager()
