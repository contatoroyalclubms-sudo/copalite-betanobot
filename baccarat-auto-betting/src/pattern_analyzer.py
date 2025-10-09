"""
📊 PATTERN ANALYZER SYSTEM 
Sistema avançado de análise de padrões para Baccarat
Implementa detecção de streaks, alternações, clusters e probabilidades
"""

import asyncio
import numpy as np
import pandas as pd
import logging
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import json
from pathlib import Path
from collections import deque, Counter
import math

class GameResult(Enum):
    """Resultados possíveis do Baccarat"""
    BANKER = "B"
    PLAYER = "P"
    TIE = "T"

@dataclass
class GameRound:
    """Representa uma rodada do jogo"""
    round_number: int
    result: GameResult
    timestamp: str
    shoe_number: int
    banker_total: Optional[int] = None
    player_total: Optional[int] = None
    
class PatternType(Enum):
    """Tipos de padrões detectados"""
    STREAK = "streak"
    ALTERNATION = "alternation"  
    DOUBLE_CHOP = "double_chop"
    CLUSTER = "cluster"
    ZIGZAG = "zigzag"
    DRAGON = "dragon"

@dataclass
class Pattern:
    """Representa um padrão detectado"""
    pattern_type: PatternType
    sequence: List[GameResult]
    confidence: float
    start_round: int
    end_round: int
    probability: float

@dataclass  
class Prediction:
    """Representa uma predição baseada em análise"""
    next_result: GameResult
    confidence: float
    pattern_basis: List[Pattern]
    kelly_fraction: float
    expected_value: float

class PatternAnalyzer:
    """Sistema avançado de análise de padrões do Baccarat"""
    
    def __init__(self, max_history: int = 500):
        self.max_history = max_history
        self.game_history: deque = deque(maxlen=max_history)
        self.patterns: List[Pattern] = []
        self.logger = self._setup_logging()
        
        # Configurações de análise
        self.min_streak_length = 3
        self.min_pattern_confidence = 0.6
        self.lookback_window = 20
        
        # Probabilidades teóricas do Baccarat (sem comissão)
        self.theoretical_probs = {
            GameResult.BANKER: 0.4585,
            GameResult.PLAYER: 0.4462, 
            GameResult.TIE: 0.0953
        }
        
        # Histórico de sapatos para análise avançada
        self.shoe_history: Dict[int, List[GameRound]] = {}
        self.current_shoe = 1
    
    def _setup_logging(self) -> logging.Logger:
        """Configura sistema de logging"""
        logger = logging.getLogger("PatternAnalyzer")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def add_game_result(self, result: GameResult, round_number: int, 
                       timestamp: str, shoe_number: int = None) -> None:
        """Adiciona resultado de uma nova rodada"""
        if shoe_number is None:
            shoe_number = self.current_shoe
        
        # Detectar novo sapato
        if shoe_number > self.current_shoe:
            self.current_shoe = shoe_number
            self.logger.info(f"🎯 Novo sapato detectado: #{shoe_number}")
        
        game_round = GameRound(
            round_number=round_number,
            result=result,
            timestamp=timestamp,
            shoe_number=shoe_number
        )
        
        self.game_history.append(game_round)
        
        # Organizar por sapato
        if shoe_number not in self.shoe_history:
            self.shoe_history[shoe_number] = []
        self.shoe_history[shoe_number].append(game_round)
        
        # Atualizar análises após cada nova rodada
        self._update_patterns()
        
        self.logger.info(f"📊 Resultado adicionado: {result.value} (Round {round_number})")
    
    def _update_patterns(self) -> None:
        """Atualiza detecção de padrões após novo resultado"""
        if len(self.game_history) < 3:
            return
        
        self.patterns.clear()
        
        # Detectar diferentes tipos de padrões
        self.patterns.extend(self._detect_streaks())
        self.patterns.extend(self._detect_alternations())
        self.patterns.extend(self._detect_clusters())
        self.patterns.extend(self._detect_zigzag_patterns())
        self.patterns.extend(self._detect_dragon_patterns())
        
        # Filtrar padrões por confiança mínima
        self.patterns = [p for p in self.patterns if p.confidence >= self.min_pattern_confidence]
        
        self.logger.debug(f"🔍 Padrões detectados: {len(self.patterns)}")
    
    def _detect_streaks(self) -> List[Pattern]:
        """Detecta sequências consecutivas (streaks) de B ou P"""
        patterns = []
        
        if len(self.game_history) < self.min_streak_length:
            return patterns
        
        current_streak = []
        current_result = None
        
        for i, game_round in enumerate(self.game_history):
            if game_round.result == GameResult.TIE:
                continue  # Ignorar ties em streaks
            
            if game_round.result == current_result:
                current_streak.append(game_round)
            else:
                # Finalizar streak anterior se suficientemente longo
                if len(current_streak) >= self.min_streak_length:
                    confidence = min(0.9, len(current_streak) * 0.15 + 0.4)
                    probability = self._calculate_streak_probability(len(current_streak))
                    
                    pattern = Pattern(
                        pattern_type=PatternType.STREAK,
                        sequence=[r.result for r in current_streak],
                        confidence=confidence,
                        start_round=current_streak[0].round_number,
                        end_round=current_streak[-1].round_number,
                        probability=probability
                    )
                    patterns.append(pattern)
                
                # Iniciar novo streak
                current_streak = [game_round]
                current_result = game_round.result
        
        # Verificar último streak
        if len(current_streak) >= self.min_streak_length:
            confidence = min(0.9, len(current_streak) * 0.15 + 0.4)
            probability = self._calculate_streak_probability(len(current_streak))
            
            pattern = Pattern(
                pattern_type=PatternType.STREAK,
                sequence=[r.result for r in current_streak],
                confidence=confidence,
                start_round=current_streak[0].round_number,
                end_round=current_streak[-1].round_number,
                probability=probability
            )
            patterns.append(pattern)
        
        return patterns
    
    def _detect_alternations(self) -> List[Pattern]:
        """Detecta padrões de alternância entre B e P"""
        patterns = []
        
        if len(self.game_history) < 6:
            return patterns
        
        # Filtrar ties para análise de alternância
        filtered_results = [r for r in self.game_history if r.result != GameResult.TIE]
        
        if len(filtered_results) < 6:
            return patterns
        
        # Procurar sequências alternadas
        for i in range(len(filtered_results) - 5):
            sequence = filtered_results[i:i+6]
            results = [r.result for r in sequence]
            
            # Verificar se é alternância pura
            is_alternating = True
            for j in range(1, len(results)):
                if results[j] == results[j-1]:
                    is_alternating = False
                    break
            
            if is_alternating:
                confidence = 0.7 + (len(results) - 6) * 0.05
                probability = self._calculate_alternation_probability(len(results))
                
                pattern = Pattern(
                    pattern_type=PatternType.ALTERNATION,
                    sequence=results,
                    confidence=min(confidence, 0.95),
                    start_round=sequence[0].round_number,
                    end_round=sequence[-1].round_number,
                    probability=probability
                )
                patterns.append(pattern)
        
        return patterns
    
    def _detect_clusters(self) -> List[Pattern]:
        """Detecta clusters de resultados similares em janelas pequenas"""
        patterns = []
        
        if len(self.game_history) < 8:
            return patterns
        
        window_size = 8
        
        for i in range(len(self.game_history) - window_size + 1):
            window = list(self.game_history)[i:i+window_size]
            results = [r.result for r in window if r.result != GameResult.TIE]
            
            if len(results) < 5:
                continue
            
            # Contar frequências
            counter = Counter(results)
            most_common = counter.most_common(1)[0]
            
            # Cluster se um resultado domina (>= 70%)
            if most_common[1] >= len(results) * 0.7:
                confidence = (most_common[1] / len(results) - 0.5) * 2
                probability = self._calculate_cluster_probability(most_common[1], len(results))
                
                pattern = Pattern(
                    pattern_type=PatternType.CLUSTER,
                    sequence=results,
                    confidence=confidence,
                    start_round=window[0].round_number,
                    end_round=window[-1].round_number,
                    probability=probability
                )
                patterns.append(pattern)
        
        return patterns
    
    def _detect_zigzag_patterns(self) -> List[Pattern]:
        """Detecta padrões zigzag (double chop: BP BP BP...)"""
        patterns = []
        
        if len(self.game_history) < 8:
            return patterns
        
        # Filtrar ties
        filtered_results = [r for r in self.game_history if r.result != GameResult.TIE]
        
        if len(filtered_results) < 8:
            return patterns
        
        # Procurar padrões de double chop
        for i in range(len(filtered_results) - 7):
            sequence = filtered_results[i:i+8]
            results = [r.result for r in sequence]
            
            # Verificar padrão BP BP BP BP
            is_double_chop = True
            for j in range(0, len(results) - 1, 2):
                if j + 1 < len(results):
                    if results[j] == results[j+1]:  # Não deve haver pares iguais
                        is_double_chop = False
                        break
                    if j > 0:
                        # Verificar se mantém alternância de pares
                        if results[j] != results[j-2] or results[j+1] != results[j-1]:
                            is_double_chop = False
                            break
            
            if is_double_chop and len(set(results)) == 2:  # Apenas B e P
                confidence = 0.75
                probability = self._calculate_zigzag_probability(len(results))
                
                pattern = Pattern(
                    pattern_type=PatternType.DOUBLE_CHOP,
                    sequence=results,
                    confidence=confidence,
                    start_round=sequence[0].round_number,
                    end_round=sequence[-1].round_number,
                    probability=probability
                )
                patterns.append(pattern)
        
        return patterns
    
    def _detect_dragon_patterns(self) -> List[Pattern]:
        """Detecta padrões Dragon (longas sequências dominadas por um resultado)"""
        patterns = []
        
        if len(self.game_history) < 15:
            return patterns
        
        window_size = 15
        
        for i in range(len(self.game_history) - window_size + 1):
            window = list(self.game_history)[i:i+window_size]
            results = [r.result for r in window if r.result != GameResult.TIE]
            
            if len(results) < 10:
                continue
            
            counter = Counter(results)
            most_common = counter.most_common(1)[0]
            
            # Dragon se um resultado domina (>= 80%)
            if most_common[1] >= len(results) * 0.8:
                confidence = (most_common[1] / len(results) - 0.6) * 2.5
                probability = self._calculate_dragon_probability(most_common[1], len(results))
                
                pattern = Pattern(
                    pattern_type=PatternType.DRAGON,
                    sequence=results,
                    confidence=min(confidence, 0.95),
                    start_round=window[0].round_number,
                    end_round=window[-1].round_number,
                    probability=probability
                )
                patterns.append(pattern)
        
        return patterns
    
    def _calculate_streak_probability(self, length: int) -> float:
        """Calcula probabilidade teórica de um streak"""
        # P(streak de B) ou P(streak de P)
        p_b = self.theoretical_probs[GameResult.BANKER]
        p_p = self.theoretical_probs[GameResult.PLAYER]
        
        return max(p_b ** length, p_p ** length)
    
    def _calculate_alternation_probability(self, length: int) -> float:
        """Calcula probabilidade de alternância"""
        # Probabilidade simplificada de alternância perfeita
        p_b = self.theoretical_probs[GameResult.BANKER]
        p_p = self.theoretical_probs[GameResult.PLAYER]
        
        return (p_b * p_p) ** (length // 2)
    
    def _calculate_cluster_probability(self, dominant_count: int, total: int) -> float:
        """Calcula probabilidade de cluster"""
        from math import comb
        
        p = max(self.theoretical_probs[GameResult.BANKER], 
                self.theoretical_probs[GameResult.PLAYER])
        
        # Probabilidade binomial
        return comb(total, dominant_count) * (p ** dominant_count) * ((1-p) ** (total - dominant_count))
    
    def _calculate_zigzag_probability(self, length: int) -> float:
        """Calcula probabilidade de padrão zigzag"""
        p_b = self.theoretical_probs[GameResult.BANKER]
        p_p = self.theoretical_probs[GameResult.PLAYER]
        
        return (p_b * p_p) ** (length // 2)
    
    def _calculate_dragon_probability(self, dominant_count: int, total: int) -> float:
        """Calcula probabilidade de padrão Dragon"""
        return self._calculate_cluster_probability(dominant_count, total) * 0.5
    
    def analyze_current_trends(self) -> Dict[str, any]:
        """Analisa tendências atuais baseadas no histórico recente"""
        if len(self.game_history) < 10:
            return {"status": "insufficient_data"}
        
        recent_games = list(self.game_history)[-self.lookback_window:]
        recent_results = [r.result for r in recent_games if r.result != GameResult.TIE]
        
        if len(recent_results) < 5:
            return {"status": "insufficient_data"}
        
        # Estatísticas básicas
        counter = Counter(recent_results)
        total_non_tie = len(recent_results)
        
        banker_freq = counter[GameResult.BANKER] / total_non_tie
        player_freq = counter[GameResult.PLAYER] / total_non_tie
        
        # Detectar tendência atual
        last_5 = recent_results[-5:]
        last_5_counter = Counter(last_5)
        
        # Streak atual
        current_streak_length = 1
        if len(recent_results) > 1:
            current_result = recent_results[-1]
            for i in range(len(recent_results) - 2, -1, -1):
                if recent_results[i] == current_result:
                    current_streak_length += 1
                else:
                    break
        
        return {
            "status": "analyzed",
            "banker_frequency": banker_freq,
            "player_frequency": player_freq,
            "current_streak": {
                "result": recent_results[-1].value,
                "length": current_streak_length
            },
            "last_5_games": [r.value for r in last_5],
            "dominant_in_last_5": last_5_counter.most_common(1)[0][0].value,
            "patterns_detected": len(self.patterns),
            "strongest_pattern": self._get_strongest_pattern()
        }
    
    def _get_strongest_pattern(self) -> Dict[str, any]:
        """Retorna o padrão com maior confiança"""
        if not self.patterns:
            return {"type": "none"}
        
        strongest = max(self.patterns, key=lambda p: p.confidence)
        
        return {
            "type": strongest.pattern_type.value,
            "confidence": strongest.confidence,
            "sequence_length": len(strongest.sequence),
            "last_result": strongest.sequence[-1].value
        }
    
    def predict_next_result(self) -> Prediction:
        """Prediz próximo resultado baseado em análise de padrões"""
        if len(self.game_history) < 5:
            # Predição padrão baseada em probabilidades teóricas
            return Prediction(
                next_result=GameResult.BANKER,  # Ligeiramente mais provável
                confidence=0.51,
                pattern_basis=[],
                kelly_fraction=0.0,
                expected_value=0.0
            )
        
        # Analisar padrões ativos
        active_patterns = [p for p in self.patterns if p.end_round >= 
                          self.game_history[-1].round_number - 3]
        
        if not active_patterns:
            # Análise baseada em frequência recente
            recent_games = list(self.game_history)[-10:]
            recent_results = [r.result for r in recent_games if r.result != GameResult.TIE]
            
            if recent_results:
                counter = Counter(recent_results)
                # Apostar no resultado menos frequente (regressão à média)
                least_common = counter.most_common()[-1][0]
                
                confidence = 0.52 + (len(recent_results) - counter[least_common]) * 0.02
                
                return Prediction(
                    next_result=least_common,
                    confidence=min(confidence, 0.65),
                    pattern_basis=[],
                    kelly_fraction=self._calculate_kelly_fraction(confidence - 0.5, 1.95),
                    expected_value=(confidence - 0.5) * 1.95
                )
        
        # Usar padrão mais forte para predição
        strongest_pattern = max(active_patterns, key=lambda p: p.confidence)
        
        predicted_result = self._predict_from_pattern(strongest_pattern)
        confidence = strongest_pattern.confidence * 0.8  # Reduzir confiança na predição
        
        kelly_fraction = self._calculate_kelly_fraction(confidence - 0.5, 1.95)
        expected_value = (confidence - 0.5) * 1.95
        
        return Prediction(
            next_result=predicted_result,
            confidence=confidence,
            pattern_basis=[strongest_pattern],
            kelly_fraction=kelly_fraction,
            expected_value=expected_value
        )
    
    def _predict_from_pattern(self, pattern: Pattern) -> GameResult:
        """Prediz próximo resultado baseado em um padrão específico"""
        if pattern.pattern_type == PatternType.STREAK:
            # Continuar streak com probabilidade decrescente
            return pattern.sequence[-1]
        
        elif pattern.pattern_type == PatternType.ALTERNATION:
            # Alternar para o próximo na sequência
            last_result = pattern.sequence[-1]
            return GameResult.PLAYER if last_result == GameResult.BANKER else GameResult.BANKER
        
        elif pattern.pattern_type == PatternType.DOUBLE_CHOP:
            # Seguir padrão de double chop
            sequence = pattern.sequence
            if len(sequence) >= 2:
                # Próximo par será o oposto do último par
                last_pair = sequence[-2:]
                if last_pair[0] == GameResult.BANKER:
                    return GameResult.PLAYER
                else:
                    return GameResult.BANKER
        
        elif pattern.pattern_type in [PatternType.CLUSTER, PatternType.DRAGON]:
            # Continuar com resultado dominante
            counter = Counter(pattern.sequence)
            return counter.most_common(1)[0][0]
        
        # Default: retornar Banker (ligeiramente mais provável)
        return GameResult.BANKER
    
    def _calculate_kelly_fraction(self, edge: float, odds: float) -> float:
        """Calcula fração de Kelly para gestão de bankroll"""
        if edge <= 0 or odds <= 1:
            return 0.0
        
        # Fórmula Kelly: f = (bp - q) / b
        # onde b = odds - 1, p = probabilidade de ganhar, q = 1 - p
        b = odds - 1
        p = 0.5 + edge
        q = 1 - p
        
        kelly = (b * p - q) / b
        
        # Limitar Kelly a máximo de 25% do bankroll
        return max(0, min(kelly, 0.25))
    
    def get_statistics(self) -> Dict[str, any]:
        """Retorna estatísticas detalhadas do histórico"""
        if not self.game_history:
            return {"status": "no_data"}
        
        all_results = [r.result for r in self.game_history]
        non_tie_results = [r for r in all_results if r != GameResult.TIE]
        
        if not non_tie_results:
            return {"status": "no_valid_data"}
        
        counter = Counter(all_results)
        non_tie_counter = Counter(non_tie_results)
        
        total_games = len(all_results)
        total_non_tie = len(non_tie_results)
        
        # Calcular streaks máximos
        max_banker_streak = self._calculate_max_streak(GameResult.BANKER)
        max_player_streak = self._calculate_max_streak(GameResult.PLAYER)
        
        return {
            "total_games": total_games,
            "banker_count": counter[GameResult.BANKER],
            "player_count": counter[GameResult.PLAYER],
            "tie_count": counter[GameResult.TIE],
            "banker_percentage": non_tie_counter[GameResult.BANKER] / total_non_tie * 100,
            "player_percentage": non_tie_counter[GameResult.PLAYER] / total_non_tie * 100,
            "tie_percentage": counter[GameResult.TIE] / total_games * 100,
            "max_banker_streak": max_banker_streak,
            "max_player_streak": max_player_streak,
            "patterns_detected": len(self.patterns),
            "shoes_played": len(self.shoe_history),
            "current_shoe": self.current_shoe,
            "deviation_from_theory": {
                "banker": abs(non_tie_counter[GameResult.BANKER] / total_non_tie - 
                             self.theoretical_probs[GameResult.BANKER]) * 100,
                "player": abs(non_tie_counter[GameResult.PLAYER] / total_non_tie - 
                             self.theoretical_probs[GameResult.PLAYER]) * 100
            }
        }
    
    def _calculate_max_streak(self, result: GameResult) -> int:
        """Calcula streak máximo para um resultado específico"""
        max_streak = 0
        current_streak = 0
        
        for game_round in self.game_history:
            if game_round.result == result:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            elif game_round.result != GameResult.TIE:  # Ignorar ties
                current_streak = 0
        
        return max_streak
    
    def save_analysis(self, filename: str = None) -> str:
        """Salva análise completa em arquivo JSON"""
        if filename is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"logs/pattern_analysis_{timestamp}.json"
        
        data = {
            "timestamp": str(pd.Timestamp.now()),
            "statistics": self.get_statistics(),
            "trends": self.analyze_current_trends(),
            "patterns": [
                {
                    "type": p.pattern_type.value,
                    "sequence": [r.value for r in p.sequence],
                    "confidence": p.confidence,
                    "probability": p.probability,
                    "start_round": p.start_round,
                    "end_round": p.end_round
                }
                for p in self.patterns
            ],
            "game_history": [
                {
                    "round": r.round_number,
                    "result": r.result.value,
                    "timestamp": r.timestamp,
                    "shoe": r.shoe_number
                }
                for r in self.game_history
            ]
        }
        
        filepath = Path(filename)
        filepath.parent.mkdir(exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"📊 Análise salva em: {filename}")
        return str(filepath)


# Função de teste standalone
def test_pattern_analyzer():
    """Testa o analisador de padrões"""
    analyzer = PatternAnalyzer()
    
    # Simular dados de teste
    import random
    from datetime import datetime, timedelta
    
    print("🧪 Testando Pattern Analyzer...")
    
    # Adicionar resultados simulados
    results = [GameResult.BANKER, GameResult.PLAYER, GameResult.TIE]
    weights = [0.46, 0.44, 0.10]  # Probabilidades aproximadas do Baccarat
    
    base_time = datetime.now()
    
    for i in range(50):
        result = random.choices(results, weights=weights)[0]
        timestamp = (base_time + timedelta(minutes=i*2)).isoformat()
        analyzer.add_game_result(result, i+1, timestamp, 1)
    
    # Obter estatísticas
    stats = analyzer.get_statistics()
    print(f"\n📊 Estatísticas:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Analisar tendências
    trends = analyzer.analyze_current_trends()
    print(f"\n📈 Tendências:")
    for key, value in trends.items():
        print(f"  {key}: {value}")
    
    # Fazer predição
    prediction = analyzer.predict_next_result()
    print(f"\n🔮 Predição:")
    print(f"  Próximo resultado: {prediction.next_result.value}")
    print(f"  Confiança: {prediction.confidence:.2%}")
    print(f"  Kelly fraction: {prediction.kelly_fraction:.3f}")
    print(f"  Expected value: {prediction.expected_value:.3f}")
    
    # Salvar análise
    filename = analyzer.save_analysis()
    print(f"\n💾 Análise salva em: {filename}")


if __name__ == "__main__":
    test_pattern_analyzer()
