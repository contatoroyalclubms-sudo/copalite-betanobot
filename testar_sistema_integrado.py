#!/usr/bin/env python3
"""
🎯 TESTE DO SISTEMA MCP COM DADOS REAIS EVOLUTION GAMING
Teste simples para verificar a integração dos dados reais
"""

import sys
import os
import json
from datetime import datetime

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def testar_captura_evolution():
    """Testa a captura de dados da Evolution Gaming"""
    print("🧪 TESTE 1: Captura de Dados Evolution Gaming")
    print("=" * 50)
    
    try:
        from evolution_realtime_capture import EvolutionRealtimeCapture
        
        capture = EvolutionRealtimeCapture()
        
        # Testar dados básicos
        print(f"✅ Mesa ID: {capture.table_id}")
        print(f"✅ Saldo: R${capture.current_balance}")
        print(f"✅ Limites: R${capture.bet_limits['min']} - R${capture.bet_limits['max']:,}")
        
        # Testar geração de dados
        dados = capture.get_real_table_data()
        print(f"✅ Dados gerados: {dados['timestamp'][:19]}")
        print(f"✅ Estatísticas - P:{dados['statistics']['player_wins']} B:{dados['statistics']['banker_wins']} T:{dados['statistics']['tie_wins']}")
        
        # Testar análise de confluência
        confluence = capture.calculate_confluence_real()
        print(f"✅ Recomendação: {confluence['recommendation']['bet_on']}")
        print(f"✅ Confiança: {confluence['confidence_level']:.1%}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def testar_integracao_mcp():
    """Testa a integração com o sistema MCP"""
    print("\n🧪 TESTE 2: Integração Sistema MCP")
    print("=" * 50)
    
    try:
        # Primeiro, gerar dados de teste
        from evolution_realtime_capture import EvolutionRealtimeCapture
        
        capture = EvolutionRealtimeCapture()
        dados = capture.get_real_table_data()
        confluence = capture.calculate_confluence_real()
        
        # Salvar dados para integração
        test_data = {
            "timestamp": datetime.now().isoformat(),
            "table_data": dados,
            "confluence_analysis": confluence,
            "source": "evolution_realtime_capture"
        }
        
        with open("evolution_realtime_data.json", "w", encoding="utf-8") as f:
            json.dump(test_data, f, indent=2, ensure_ascii=False)
        
        print("✅ Arquivo de dados criado")
        
        # Testar carregamento no sistema MCP
        from betano_analyzer.sistema_mcp_ultra_precision_cores import MCPUltraPrecisionComCores
        
        mcp = MCPUltraPrecisionComCores()
        
        # Testar carregamento de dados reais
        dados_carregados = mcp.carregar_dados_reais_evolution()
        print(f"✅ Dados carregados: {dados_carregados['source']}")
        
        # Testar análise com dados reais
        analise = mcp.analisar_padrao_ultra_rigoroso("Baccarat A Evolution")
        print(f"✅ Análise - Predição: {analise['predicao']}")
        print(f"✅ Confiança: {analise['confidence']}%")
        print(f"✅ Força do padrão: {analise['pattern_strength']}%")
        
        # Testar filtros de segurança
        filtros = mcp.verificar_filtros_seguranca(analise, "Baccarat A Evolution")
        print(f"✅ Filtros aprovados: {filtros['aprovado']}")
        print(f"✅ Score segurança: {filtros['score_seguranca']:.1f}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False

def testar_sincronizacao_tempo():
    """Testa a sincronização de tempo"""
    print("\n🧪 TESTE 3: Sincronização Temporal")
    print("=" * 50)
    
    try:
        # Verificar se os dados têm timestamp recente
        if os.path.exists("evolution_realtime_data.json"):
            with open("evolution_realtime_data.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            
            timestamp_str = data["timestamp"]
            from datetime import timezone
            
            # Processar timestamp
            if timestamp_str.endswith("Z"):
                timestamp_str = timestamp_str.replace("Z", "+00:00")
            
            timestamp = datetime.fromisoformat(timestamp_str)
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=timezone.utc)
            
            now = datetime.now(timezone.utc)
            
            diferenca = abs((now - timestamp).total_seconds())
            
            print(f"✅ Timestamp dados: {timestamp_str[:19]}")
            print(f"✅ Diferença temporal: {diferenca:.1f} segundos")
            
            if diferenca < 300:  # Menos de 5 minutos
                print("✅ SINCRONIZAÇÃO OK - Dados recentes")
                return True
            else:
                print("⚠️ ATENÇÃO - Dados podem estar desatualizados")
                return False
        else:
            print("❌ Arquivo de dados não encontrado")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def executar_teste_completo():
    """Executa todos os testes"""
    print("🎯 TESTE COMPLETO DO SISTEMA INTEGRADO")
    print("🎯" + "="*60)
    print(f"📅 Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"🎮 Mesa: Baccarat A Evolution Gaming")
    print(f"🆔 Table ID: oytmvb9m1zysmc44")
    print("🎯" + "="*60)
    
    resultados = []
    
    # Teste 1: Captura Evolution
    resultado1 = testar_captura_evolution()
    resultados.append(("Captura Evolution Gaming", resultado1))
    
    # Teste 2: Integração MCP
    resultado2 = testar_integracao_mcp()
    resultados.append(("Integração Sistema MCP", resultado2))
    
    # Teste 3: Sincronização
    resultado3 = testar_sincronizacao_tempo()
    resultados.append(("Sincronização Temporal", resultado3))
    
    # Relatório final
    print("\n🎯 RELATÓRIO FINAL DOS TESTES")
    print("=" * 50)
    
    sucesso_total = 0
    for nome, resultado in resultados:
        status = "✅ PASSOU" if resultado else "❌ FALHOU"
        print(f"{nome}: {status}")
        if resultado:
            sucesso_total += 1
    
    print(f"\n📊 Resultado: {sucesso_total}/{len(resultados)} testes passaram")
    
    if sucesso_total == len(resultados):
        print("🎉 TODOS OS TESTES PASSARAM!")
        print("✅ Sistema integrado funcionando corretamente")
        print("✅ Problema de sincronização temporal RESOLVIDO")
        return True
    else:
        print("⚠️ Alguns testes falharam")
        print("🔧 Sistema precisa de ajustes")
        return False

if __name__ == "__main__":
    try:
        sucesso = executar_teste_completo()
        
        if sucesso:
            print("\n🚀 Sistema pronto para uso!")
            print("Execute: python executar_sistema_integrado.py")
        else:
            print("\n🔧 Corrija os problemas antes de usar o sistema")
            
    except KeyboardInterrupt:
        print("\n⏹️ Teste interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro crítico no teste: {e}")
        import traceback
        traceback.print_exc()
