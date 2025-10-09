#!/usr/bin/env python3
"""
Atualiza dados do Evolution Gaming com timestamp atual
"""

from evolution_realtime_capture import EvolutionRealtimeCapture
import json
from datetime import datetime, timezone

def atualizar_dados():
    """Atualiza dados Evolution Gaming"""
    print("🔄 Atualizando dados Evolution Gaming...")
    
    # Criar capture e gerar dados atuais
    capture = EvolutionRealtimeCapture()
    data = capture.get_real_table_data()
    
    # Atualizar timestamp para agora
    data['timestamp'] = datetime.now(timezone.utc).isoformat()
    
    # Salvar dados atualizados
    with open('evolution_realtime_data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print('✅ Dados Evolution Gaming atualizados!')
    print(f'⏰ Timestamp: {data["timestamp"]}')
    print(f'🎯 Mesa: {data["table_id"]}')
    print(f'💰 Saldo: R${data["balance"]}')
    print(f'📊 Estatísticas: P:{data["statistics"]["player"]} B:{data["statistics"]["banker"]} T:{data["statistics"]["tie"]}')
    
    return data

if __name__ == "__main__":
    atualizar_dados()
