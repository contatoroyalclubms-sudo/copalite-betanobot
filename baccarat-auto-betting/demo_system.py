"""
🎮 DEMO SYSTEM - Sistema de Demonstração Completa
Demonstra todas as funcionalidades do sistema em modo simulado
"""

import asyncio
import random
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Adicionar src ao path
sys.path.append(str(Path(__file__).parent / "src"))

from src.pattern_analyzer import PatternAnalyzer, GameResult
from src.kelly_manager import KellyManager

class BaccaratSimulator:
    """Simulador de jogo de Baccarat para demonstração"""
    
    def __init__(self):
        self.round_number = 0
        self.shoe_number = 1
        
        # Probabilidades reais do Baccarat
        self.probabilities = {
            GameResult.BANKER: 0.4585,
            GameResult.PLAYER: 0.4462,
            GameResult.TIE: 0.0953
        }
    
    def simulate_round(self) -> GameResult:
        """Simula uma rodada de Baccarat"""
        self.round_number += 1
        
        # Gerar resultado baseado nas probabilidades
        rand = random.random()
        if rand < self.probabilities[GameResult.BANKER]:
            return GameResult.BANKER
        elif rand < self.probabilities[GameResult.BANKER] + self.probabilities[GameResult.PLAYER]:
            return GameResult.PLAYER
        else:
            return GameResult.TIE
    
    def new_shoe(self):
        """Inicia novo sapato"""
        self.shoe_number += 1
        self.round_number = 0


async def demonstrate_system():
    """Demonstração completa do sistema"""
    
    print("🎮 DEMONSTRAÇÃO COMPLETA - Sistema Baccarat")
    print("=" * 60)
    
    # Inicializar componentes
    print("\n🚀 INICIALIZANDO COMPONENTES...")
    simulator = BaccaratSimulator()
    pattern_analyzer = PatternAnalyzer(max_history=200)
    kelly_manager = KellyManager(initial_bankroll=1000.0)
    
    print("✅ Simulador de Baccarat inicializado")
    print("✅ Analisador de Padrões inicializado") 
    print("✅ Kelly Manager inicializado")
    
    # Iniciar sessão
    session_id = kelly_manager.start_session("demo_session")
    print(f"\n🎯 Sessão iniciada: {session_id}")
    
    print("\n" + "=" * 60)
    print("🎲 INICIANDO SIMULAÇÃO DE JOGO")
    print("=" * 60)
    
    total_rounds = 50
    bets_made = 0
    
    for round_num in range(1, total_rounds + 1):
        
        # Simular resultado
        result = simulator.simulate_round()
        timestamp = datetime.now().isoformat()
        
        # Adicionar ao analisador
        pattern_analyzer.add_game_result(
            result, round_num, timestamp, simulator.shoe_number
        )
        
        print(f"\nRound {round_num:2d}: {result.value} ", end="")
        
        # Fazer análise após algumas rodadas
        if round_num >= 5:
            
            # Obter predição
            prediction = pattern_analyzer.predict_next_result()
            
            print(f"| Pred: {prediction.next_result.value} ({prediction.confidence:.0%}) ", end="")
            
            # Decidir se apostar baseado na confiança
            if prediction.confidence >= 0.58:  # Limiar de confiança
                
                # Calcular tamanho da aposta
                bet_type = prediction.next_result.value.lower()
                bet_size, kelly_info = kelly_manager.calculate_bet_size(
                    bet_type, prediction.confidence
                )
                
                if bet_size > 0:
                    # Registrar aposta
                    odds = 1.95 if bet_type == "banker" else 2.00
                    bet_id = kelly_manager.place_bet(bet_type, bet_size, odds, prediction.confidence)
                    
                    # Simular próximo resultado para resolver aposta
                    next_result = simulator.simulate_round()
                    round_num += 1
                    
                    # Resolver aposta
                    if next_result.value.lower() == bet_type:
                        result_status = "win"
                        print(f"| BET: {bet_type.upper()} ${bet_size:.0f} -> WIN! ", end="")
                    elif next_result == GameResult.TIE:
                        result_status = "push"
                        print(f"| BET: {bet_type.upper()} ${bet_size:.0f} -> PUSH ", end="")
                    else:
                        result_status = "loss"
                        print(f"| BET: {bet_type.upper()} ${bet_size:.0f} -> LOSS ", end="")
                    
                    resolution = kelly_manager.resolve_bet(bet_id, result_status)
                    print(f"| P&L: ${resolution['profit_loss']:+.0f} | Bank: ${resolution['new_bankroll']:.0f}")
                    
                    bets_made += 1
                    
                    # Adicionar resultado ao analisador
                    pattern_analyzer.add_game_result(
                        next_result, round_num, datetime.now().isoformat(), simulator.shoe_number
                    )
                else:
                    print(f"| NO BET: {kelly_info.get('status', 'No edge')}")
            else:
                print(f"| WAIT: Confiança baixa")
        
        # Novo sapato a cada 30 rodadas
        if round_num % 30 == 0:
            simulator.new_shoe()
            print(f"\n🔄 Novo Sapato #{simulator.shoe_number}")
        
        # Verificar proteções
        if kelly_manager.is_protected:
            print(f"\n🛑 SISTEMA PROTEGIDO: {kelly_manager.protection_reason}")
            break
        
        # Pequena pausa para visualização
        await asyncio.sleep(0.1)
    
    print("\n" + "=" * 60)
    print("📊 RELATÓRIO FINAL")
    print("=" * 60)
    
    # Estatísticas do Pattern Analyzer
    stats = pattern_analyzer.get_statistics()
    print(f"\n🧠 ANÁLISE DE PADRÕES:")
    print(f"   Total de jogos: {stats['total_games']}")
    print(f"   Banker: {stats['banker_percentage']:.1f}% ({stats['banker_count']})")
    print(f"   Player: {stats['player_percentage']:.1f}% ({stats['player_count']})")
    print(f"   Tie: {stats['tie_percentage']:.1f}% ({stats['tie_count']})")
    print(f"   Max Banker streak: {stats['max_banker_streak']}")
    print(f"   Max Player streak: {stats['max_player_streak']}")
    print(f"   Padrões detectados: {stats['patterns_detected']}")
    
    # Tendências atuais
    trends = pattern_analyzer.analyze_current_trends()
    if trends['status'] == 'analyzed':
        print(f"\n📈 TENDÊNCIAS ATUAIS:")
        print(f"   Banker freq: {trends['banker_frequency']:.0%}")
        print(f"   Player freq: {trends['player_frequency']:.0%}")
        print(f"   Streak atual: {trends['current_streak']['result']} x{trends['current_streak']['length']}")
        print(f"   Padrão mais forte: {trends['strongest_pattern']['type']}")
    
    # Performance do Kelly Manager
    performance = kelly_manager.get_performance_metrics()
    session_summary = kelly_manager.end_session()
    
    print(f"\n💰 PERFORMANCE FINANCEIRA:")
    print(f"   Bankroll inicial: ${performance['bankroll']['initial']:.2f}")
    print(f"   Bankroll final: ${performance['bankroll']['current']:.2f}")
    print(f"   Lucro/Prejuízo: ${performance['bankroll']['total_profit']:+.2f}")
    print(f"   ROI: {performance['bankroll']['roi_percent']:+.1f}%")
    print(f"   Apostas realizadas: {bets_made}")
    print(f"   Win Rate: {performance['betting']['win_rate']:.1f}%")
    print(f"   Drawdown máximo: {performance['risk']['max_drawdown']:.1f}%")
    
    # Performance por tipo de aposta
    if performance['by_bet_type']:
        print(f"\n📊 PERFORMANCE POR TIPO:")
        for bet_type, data in performance['by_bet_type'].items():
            print(f"   {bet_type.upper()}: {data['count']} apostas, "
                  f"Win Rate: {data['win_rate']:.1f}%, "
                  f"ROI: {data['roi']:+.1f}%")
    
    print(f"\n🎯 RESUMO DA SESSÃO:")
    print(f"   Duração: {session_summary['duration_minutes']:.1f} minutos")
    print(f"   Total apostado: ${session_summary['total_wagered']:.2f}")
    print(f"   Resultado final: ${session_summary['net_profit']:+.2f}")
    
    # Salvar relatórios
    pattern_file = pattern_analyzer.save_analysis()
    performance_file = kelly_manager.export_performance_report()
    
    print(f"\n💾 RELATÓRIOS SALVOS:")
    print(f"   Análise de padrões: {pattern_file}")
    print(f"   Performance: {performance_file}")
    
    print("\n🎉 DEMONSTRAÇÃO CONCLUÍDA!")
    
    return session_summary


async def main():
    """Função principal da demonstração"""
    print("🎮 Sistema de Demonstração Baccarat")
    print("Pressione Ctrl+C para interromper")
    print()
    
    try:
        summary = await demonstrate_system()
        
        if summary['net_profit'] > 0:
            print(f"\n✅ SESSÃO LUCRATIVA: +${summary['net_profit']:.2f}")
        else:
            print(f"\n❌ SESSÃO COM PREJUÍZO: ${summary['net_profit']:.2f}")
            
    except KeyboardInterrupt:
        print("\n\n👤 Demonstração interrompida pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro na demonstração: {e}")


if __name__ == "__main__":
    asyncio.run(main())
