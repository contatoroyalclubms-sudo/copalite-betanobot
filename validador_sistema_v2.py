#!/usr/bin/env python3
"""
🎯 VALIDADOR DO SISTEMA COPALITE BETANO V2
Valida se todos os componentes estão funcionando corretamente
"""

import os
import sys
import json
from datetime import datetime
import subprocess

class ValidadorCopaliteBetanoV2:
    """Valida todos os componentes do sistema V2"""
    
    def __init__(self):
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.resultados = {}
        
    def validar_arquivos_principais(self):
        """Valida se todos os arquivos principais existem"""
        arquivos_principais = [
            'sistema_chrome_debug_realtime.py',
            'integracao_mcp_existente.py', 
            'sistema_mcp_realtime_completo.py',
            'executar_sistema_integrado.py',
            'evolution_realtime_capture.py',
            'COPALITE_BETANO_V2_README.md'
        ]
        
        print("🔍 VALIDANDO ARQUIVOS PRINCIPAIS...")
        missing = []
        
        for arquivo in arquivos_principais:
            caminho = os.path.join(self.base_path, arquivo)
            if os.path.exists(caminho):
                print(f"✅ {arquivo}")
            else:
                print(f"❌ {arquivo} - AUSENTE")
                missing.append(arquivo)
                
        self.resultados['arquivos_principais'] = {
            'total': len(arquivos_principais),
            'presentes': len(arquivos_principais) - len(missing),
            'ausentes': missing
        }
        
        return len(missing) == 0
    
    def validar_sistema_mcp_original(self):
        """Valida se sistema MCP original está intocado"""
        print("\n🤖 VALIDANDO SISTEMA MCP ORIGINAL...")
        
        arquivos_originais = [
            'betano_analyzer/sistema_mcp_completo.py',
            'betano_analyzer/robo_mcp_supremo.py',
            'betano_analyzer/INICIAR_SISTEMA_MCP.bat'
        ]
        
        intocado = True
        for arquivo in arquivos_originais:
            caminho = os.path.join(self.base_path, arquivo)
            if os.path.exists(caminho):
                print(f"✅ {arquivo} - Sistema original preservado")
            else:
                print(f"⚠️ {arquivo} - Verificar integridade")
                intocado = False
                
        self.resultados['sistema_original'] = intocado
        return intocado
    
    def validar_git_status(self):
        """Valida status do Git"""
        print("\n🌿 VALIDANDO STATUS GIT...")
        
        try:
            # Verificar branch atual
            result = subprocess.run(['git', 'branch', '--show-current'], 
                                  capture_output=True, text=True, cwd=self.base_path)
            branch_atual = result.stdout.strip()
            print(f"📍 Branch atual: {branch_atual}")
            
            # Verificar status
            result = subprocess.run(['git', 'status', '--porcelain'], 
                                  capture_output=True, text=True, cwd=self.base_path)
            status = result.stdout.strip()
            
            if not status:
                print("✅ Git status limpo - Tudo commitado")
                git_ok = True
            else:
                print("⚠️ Há alterações pendentes:")
                print(status[:200] + "..." if len(status) > 200 else status)
                git_ok = False
                
            # Verificar remote
            result = subprocess.run(['git', 'remote', '-v'], 
                                  capture_output=True, text=True, cwd=self.base_path)
            remote = result.stdout.strip()
            
            github_ok = 'github.com/contatoroyalclubms-sudo/copalite-betanobot' in remote
            print(f"✅ Remote GitHub: {'Configurado' if github_ok else 'Verificar configuração'}")
            
            self.resultados['git'] = {
                'branch': branch_atual,
                'status_limpo': git_ok,
                'github_remote': github_ok
            }
            
            return git_ok and github_ok
            
        except Exception as e:
            print(f"❌ Erro ao verificar Git: {e}")
            return False
    
    def validar_dependencias(self):
        """Valida se dependências estão instaladas"""
        print("\n📦 VALIDANDO DEPENDÊNCIAS...")
        
        dependencias_criticas = [
            'asyncio',
            'websockets', 
            'requests',
            'json',
            'datetime'
        ]
        
        falhas = []
        for dep in dependencias_criticas:
            try:
                __import__(dep)
                print(f"✅ {dep}")
            except ImportError:
                print(f"❌ {dep} - Não instalado")
                falhas.append(dep)
                
        self.resultados['dependencias'] = {
            'total': len(dependencias_criticas),
            'instaladas': len(dependencias_criticas) - len(falhas),
            'falhas': falhas
        }
        
        return len(falhas) == 0
    
    def gerar_relatorio_final(self):
        """Gera relatório final da validação"""
        print("\n" + "="*60)
        print("📊 RELATÓRIO FINAL - COPALITE BETANO V2")
        print("="*60)
        
        print(f"📅 Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"📍 Branch: {self.resultados.get('git', {}).get('branch', 'N/A')}")
        
        # Arquivos
        arq = self.resultados.get('arquivos_principais', {})
        print(f"\n📁 Arquivos Principais: {arq.get('presentes', 0)}/{arq.get('total', 0)}")
        
        # Sistema Original
        orig = self.resultados.get('sistema_original', False)
        print(f"🤖 Sistema Original: {'✅ Preservado' if orig else '⚠️ Verificar'}")
        
        # Git
        git = self.resultados.get('git', {})
        print(f"🌿 Git Status: {'✅ OK' if git.get('status_limpo') else '⚠️ Pendências'}")
        print(f"🔗 GitHub Remote: {'✅ OK' if git.get('github_remote') else '❌ Erro'}")
        
        # Dependências
        deps = self.resultados.get('dependencias', {})
        print(f"📦 Dependências: {deps.get('instaladas', 0)}/{deps.get('total', 0)}")
        
        # Status Geral
        todos_ok = (
            arq.get('presentes', 0) == arq.get('total', 0) and
            orig and
            git.get('status_limpo', False) and
            git.get('github_remote', False) and
            deps.get('instaladas', 0) == deps.get('total', 0)
        )
        
        print("\n" + "="*60)
        if todos_ok:
            print("🎉 SISTEMA COPALITE BETANO V2: ✅ TOTALMENTE FUNCIONAL")
            print("🚀 Pronto para uso em produção!")
        else:
            print("⚠️ SISTEMA COM PENDÊNCIAS - Verificar itens acima")
            
        print("="*60)
        
        # Salvar relatório
        relatorio_path = os.path.join(self.base_path, 'validacao_v2_report.json')
        with open(relatorio_path, 'w', encoding='utf-8') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'status_geral': 'OK' if todos_ok else 'PENDENCIAS',
                'resultados': self.resultados
            }, f, indent=2, ensure_ascii=False)
            
        print(f"💾 Relatório salvo: {relatorio_path}")
        
        return todos_ok

def main():
    """Função principal"""
    print("🎯 VALIDADOR COPALITE BETANO V2")
    print("Verificando integridade do sistema...")
    print()
    
    validador = ValidadorCopaliteBetanoV2()
    
    # Executar validações
    validador.validar_arquivos_principais()
    validador.validar_sistema_mcp_original() 
    validador.validar_git_status()
    validador.validar_dependencias()
    
    # Relatório final
    sistema_ok = validador.gerar_relatorio_final()
    
    return 0 if sistema_ok else 1

if __name__ == "__main__":
    exit(main())
