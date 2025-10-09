"""
🎯 SELECTOR DISCOVERY SYSTEM
Descobre automaticamente seletores CSS para diferentes plataformas de Baccarat
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Tuple
from playwright.async_api import Page, Locator
import re
from pathlib import Path

class SelectorDiscovery:
    """Sistema inteligente de descoberta de seletores CSS"""
    
    def __init__(self, page: Page, platform: str = "betano"):
        self.page = page
        self.platform = platform
        self.logger = self._setup_logging()
        
        # Palavras-chave para diferentes elementos
        self.keywords = {
            'login': {
                'username': ['email', 'user', 'login', 'usuario', 'nickname'],
                'password': ['password', 'senha', 'pass'],
                'submit': ['entrar', 'login', 'submit', 'sign', 'connect']
            },
            
            'navigation': {
                'casino': ['casino', 'jogos', 'games'],
                'live': ['live', 'ao vivo', 'direto'],
                'baccarat': ['baccarat', 'bacará']
            },
            
            'betting': {
                'banker': ['banker', 'banqueiro', 'banco', 'b'],
                'player': ['player', 'jogador', 'j', 'p'],
                'tie': ['tie', 'empate', 't', 'egalite']
            },
            
            'game_info': {
                'balance': ['balance', 'saldo', 'wallet', 'carteira', 'funds'],
                'timer': ['timer', 'tempo', 'countdown', 'time', 'betting'],
                'roadmap': ['roadmap', 'road', 'mapa', 'historico', 'bead', 'big'],
                'result': ['result', 'resultado', 'winner', 'vencedor']
            },
            
            'chips': {
                'patterns': [r'\b\d+\b', r'chip', r'ficha', r'bet']
            }
        }
    
    def _setup_logging(self) -> logging.Logger:
        """Configura logging para descoberta de seletores"""
        logger = logging.getLogger(f"SelectorDiscovery_{self.platform}")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    async def discover_all_selectors(self) -> Dict[str, Dict[str, str]]:
        """Descobre todos os seletores necessários para a plataforma"""
        self.logger.info(f"🔍 Iniciando descoberta de seletores para {self.platform}")
        
        discovered_selectors = {
            'login': await self.discover_login_selectors(),
            'navigation': await self.discover_navigation_selectors(), 
            'betting': await self.discover_betting_selectors(),
            'game_interface': await self.discover_game_interface_selectors(),
            'game_info': await self.discover_game_info_selectors(),
            'statistics': await self.discover_statistics_selectors()
        }
        
        # Salvar seletores descobertos
        await self.save_discovered_selectors(discovered_selectors)
        
        self.logger.info(f"✅ Descoberta concluída para {self.platform}")
        return discovered_selectors
    
    async def discover_login_selectors(self) -> Dict[str, str]:
        """Descobre seletores de login"""
        self.logger.info("🔍 Descobrindo seletores de login...")
        
        selectors = {}
        
        # Procurar campo de usuário/email
        username_selectors = await self._find_input_by_keywords(
            self.keywords['login']['username'],
            input_types=['email', 'text']
        )
        if username_selectors:
            selectors['username_input'] = username_selectors[0]
        
        # Procurar campo de senha
        password_selectors = await self._find_input_by_keywords(
            self.keywords['login']['password'],
            input_types=['password']
        )
        if password_selectors:
            selectors['password_input'] = password_selectors[0]
        
        # Procurar botão de login
        login_button = await self._find_button_by_keywords(
            self.keywords['login']['submit']
        )
        if login_button:
            selectors['login_button'] = login_button[0]
        
        # Procurar formulário de login
        login_forms = await self.page.query_selector_all('form')
        for form in login_forms:
            form_inputs = await form.query_selector_all('input')
            if len(form_inputs) >= 2:  # Provavelmente login form
                form_selector = await self._get_element_selector(form)
                if form_selector:
                    selectors['login_form'] = form_selector
                    break
        
        self.logger.info(f"✅ Login seletores: {len(selectors)} encontrados")
        return selectors
    
    async def discover_navigation_selectors(self) -> Dict[str, str]:
        """Descobre seletores de navegação"""
        self.logger.info("🔍 Descobrindo seletores de navegação...")
        
        selectors = {}
        
        # Links de navegação
        nav_keywords = self.keywords['navigation']
        
        for nav_type, keywords in nav_keywords.items():
            links = await self._find_links_by_keywords(keywords)
            if links:
                selectors[f'{nav_type}_menu'] = links[0]
        
        self.logger.info(f"✅ Navegação seletores: {len(selectors)} encontrados")
        return selectors
    
    async def discover_betting_selectors(self) -> Dict[str, str]:
        """Descobre seletores de apostas"""
        self.logger.info("🔍 Descobrindo seletores de apostas...")
        
        selectors = {}
        
        # Botões de aposta (Banker, Player, Tie)
        betting_keywords = self.keywords['betting']
        
        for bet_type, keywords in betting_keywords.items():
            buttons = await self._find_button_by_keywords(keywords)
            if buttons:
                selectors[f'{bet_type}_button'] = buttons[0]
        
        # Descobrir fichas (chips)
        chip_selectors = await self._discover_chips()
        if chip_selectors:
            selectors['chips'] = chip_selectors
        
        self.logger.info(f"✅ Apostas seletores: {len(selectors)} encontrados")
        return selectors
    
    async def discover_game_interface_selectors(self) -> Dict[str, str]:
        """Descobre seletores da interface do jogo"""
        self.logger.info("🔍 Descobrindo seletores da interface do jogo...")
        
        selectors = {}
        
        # Roadmap/Histórico
        roadmap_elements = await self._find_elements_by_keywords(
            self.keywords['game_info']['roadmap'],
            ['div', 'section', 'canvas']
        )
        if roadmap_elements:
            selectors['roadmap_container'] = roadmap_elements[0]
        
        # Timer de apostas
        timer_elements = await self._find_elements_by_keywords(
            self.keywords['game_info']['timer'],
            ['div', 'span', 'time']
        )
        if timer_elements:
            selectors['betting_timer'] = timer_elements[0]
        
        # Resultado do jogo
        result_elements = await self._find_elements_by_keywords(
            self.keywords['game_info']['result'],
            ['div', 'span']
        )
        if result_elements:
            selectors['game_result'] = result_elements[0]
        
        self.logger.info(f"✅ Interface seletores: {len(selectors)} encontrados")
        return selectors
    
    async def discover_game_info_selectors(self) -> Dict[str, str]:
        """Descobre seletores de informações do jogo"""
        self.logger.info("🔍 Descobrindo seletores de informações...")
        
        selectors = {}
        
        # Saldo
        balance_elements = await self._find_elements_by_keywords(
            self.keywords['game_info']['balance'],
            ['div', 'span']
        )
        if balance_elements:
            selectors['balance'] = balance_elements[0]
        
        # Número do shoe
        shoe_patterns = [r'shoe\s*\d+', r'sapato\s*\d+', r'baralho\s*\d+']
        shoe_elements = await self._find_elements_by_text_patterns(shoe_patterns)
        if shoe_elements:
            selectors['shoe_number'] = shoe_elements[0]
        
        # Número do round
        round_patterns = [r'round\s*\d+', r'mão\s*\d+', r'hand\s*\d+']
        round_elements = await self._find_elements_by_text_patterns(round_patterns)
        if round_elements:
            selectors['round_number'] = round_elements[0]
        
        self.logger.info(f"✅ Informações seletores: {len(selectors)} encontrados")
        return selectors
    
    async def discover_statistics_selectors(self) -> Dict[str, str]:
        """Descobre seletores de estatísticas"""
        self.logger.info("🔍 Descobrindo seletores de estatísticas...")
        
        selectors = {}
        
        # Procurar contadores de B/P/T
        stats_patterns = [
            (r'banker.*?(\d+)', 'banker_count'),
            (r'player.*?(\d+)', 'player_count'), 
            (r'tie.*?(\d+)', 'tie_count'),
            (r'banqueiro.*?(\d+)', 'banker_count'),
            (r'jogador.*?(\d+)', 'player_count'),
            (r'empate.*?(\d+)', 'tie_count')
        ]
        
        for pattern, stat_name in stats_patterns:
            elements = await self._find_elements_by_text_patterns([pattern])
            if elements:
                selectors[stat_name] = elements[0]
        
        self.logger.info(f"✅ Estatísticas seletores: {len(selectors)} encontrados")
        return selectors
    
    async def _discover_chips(self) -> Dict[str, str]:
        """Descobre seletores das fichas de aposta"""
        chip_selectors = {}
        
        # Procurar elementos que parecem fichas
        possible_chips = await self.page.query_selector_all(
            'button, div, span'
        )
        
        chip_values = [1, 2, 5, 10, 25, 50, 100, 250, 500]
        
        for chip in possible_chips:
            try:
                text_content = await chip.text_content()
                if not text_content:
                    continue
                
                # Extrair números do texto
                numbers = re.findall(r'\b(\d+)\b', text_content)
                
                for number in numbers:
                    value = int(number)
                    if value in chip_values:
                        selector = await self._get_element_selector(chip)
                        if selector:
                            chip_selectors[f'chip_{value}'] = selector
                            
            except Exception:
                continue
        
        return chip_selectors
    
    async def _find_input_by_keywords(
        self, 
        keywords: List[str], 
        input_types: List[str] = None
    ) -> List[str]:
        """Encontra inputs por palavras-chave"""
        selectors = []
        
        if input_types is None:
            input_types = ['text', 'email', 'password']
        
        for input_type in input_types:
            inputs = await self.page.query_selector_all(f'input[type="{input_type}"]')
            
            for input_elem in inputs:
                try:
                    # Verificar atributos
                    attributes = ['name', 'id', 'placeholder', 'class']
                    
                    for attr in attributes:
                        attr_value = await input_elem.get_attribute(attr)
                        if attr_value and any(kw in attr_value.lower() for kw in keywords):
                            selector = await self._get_element_selector(input_elem)
                            if selector and selector not in selectors:
                                selectors.append(selector)
                                
                except Exception:
                    continue
        
        return selectors
    
    async def _find_button_by_keywords(self, keywords: List[str]) -> List[str]:
        """Encontra botões por palavras-chave"""
        selectors = []
        
        buttons = await self.page.query_selector_all('button, input[type="submit"], a')
        
        for button in buttons:
            try:
                # Verificar texto do botão
                text = await button.text_content()
                if text and any(kw in text.lower() for kw in keywords):
                    selector = await self._get_element_selector(button)
                    if selector and selector not in selectors:
                        selectors.append(selector)
                
                # Verificar atributos
                for attr in ['class', 'id', 'data-testid']:
                    attr_value = await button.get_attribute(attr)
                    if attr_value and any(kw in attr_value.lower() for kw in keywords):
                        selector = await self._get_element_selector(button)
                        if selector and selector not in selectors:
                            selectors.append(selector)
                            
            except Exception:
                continue
        
        return selectors
    
    async def _find_links_by_keywords(self, keywords: List[str]) -> List[str]:
        """Encontra links por palavras-chave"""
        selectors = []
        
        links = await self.page.query_selector_all('a')
        
        for link in links:
            try:
                # Verificar texto e href
                text = await link.text_content()
                href = await link.get_attribute('href')
                
                if text and any(kw in text.lower() for kw in keywords):
                    selector = await self._get_element_selector(link)
                    if selector and selector not in selectors:
                        selectors.append(selector)
                
                if href and any(kw in href.lower() for kw in keywords):
                    selector = await self._get_element_selector(link)
                    if selector and selector not in selectors:
                        selectors.append(selector)
                        
            except Exception:
                continue
        
        return selectors
    
    async def _find_elements_by_keywords(
        self, 
        keywords: List[str], 
        tag_names: List[str]
    ) -> List[str]:
        """Encontra elementos por palavras-chave em tags específicas"""
        selectors = []
        
        for tag in tag_names:
            elements = await self.page.query_selector_all(tag)
            
            for element in elements:
                try:
                    # Verificar classes, IDs e texto
                    for attr in ['class', 'id']:
                        attr_value = await element.get_attribute(attr)
                        if attr_value and any(kw in attr_value.lower() for kw in keywords):
                            selector = await self._get_element_selector(element)
                            if selector and selector not in selectors:
                                selectors.append(selector)
                    
                    # Verificar texto se elemento não for muito grande
                    text = await element.text_content()
                    if text and len(text) < 200:  # Evitar textos muito longos
                        if any(kw in text.lower() for kw in keywords):
                            selector = await self._get_element_selector(element)
                            if selector and selector not in selectors:
                                selectors.append(selector)
                                
                except Exception:
                    continue
        
        return selectors
    
    async def _find_elements_by_text_patterns(self, patterns: List[str]) -> List[str]:
        """Encontra elementos por padrões regex no texto"""
        selectors = []
        
        elements = await self.page.query_selector_all('*')
        
        for element in elements:
            try:
                text = await element.text_content()
                if not text or len(text) > 100:  # Evitar textos muito longos
                    continue
                
                for pattern in patterns:
                    if re.search(pattern, text, re.IGNORECASE):
                        selector = await self._get_element_selector(element)
                        if selector and selector not in selectors:
                            selectors.append(selector)
                            
            except Exception:
                continue
        
        return selectors
    
    async def _get_element_selector(self, element: Locator) -> Optional[str]:
        """Gera seletor CSS otimizado para um elemento"""
        try:
            # Tentar ID primeiro (mais específico)
            element_id = await element.get_attribute('id')
            if element_id and element_id.strip():
                return f'#{element_id}'
            
            # Tentar data-testid
            test_id = await element.get_attribute('data-testid')
            if test_id:
                return f'[data-testid="{test_id}"]'
            
            # Tentar classe única
            class_name = await element.get_attribute('class')
            if class_name:
                classes = class_name.strip().split()
                for cls in classes:
                    if cls and not any(generic in cls.lower() for generic in ['active', 'focus', 'hover']):
                        # Verificar se classe é suficientemente única
                        elements_with_class = await self.page.query_selector_all(f'.{cls}')
                        if len(elements_with_class) <= 3:  # Classe única ou quase única
                            return f'.{cls}'
            
            # Fallback: usar tag + atributos
            tag_name = await element.evaluate('el => el.tagName.toLowerCase()')
            
            # Tentar name
            name = await element.get_attribute('name')
            if name:
                return f'{tag_name}[name="{name}"]'
            
            # Tentar type
            elem_type = await element.get_attribute('type')
            if elem_type:
                return f'{tag_name}[type="{elem_type}"]'
            
            # Último recurso: xpath simplificado
            return await element.evaluate('''
                el => {
                    const path = [];
                    while (el.parentNode) {
                        let selector = el.nodeName.toLowerCase();
                        if (el.id) {
                            selector += '#' + el.id;
                            path.unshift(selector);
                            break;
                        } else {
                            const siblings = Array.from(el.parentNode.children);
                            const index = siblings.indexOf(el) + 1;
                            selector += ':nth-child(' + index + ')';
                        }
                        path.unshift(selector);
                        el = el.parentNode;
                        if (path.length > 3) break; // Limitar profundidade
                    }
                    return path.join(' > ');
                }
            ''')
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar seletor: {e}")
            return None
    
    async def save_discovered_selectors(self, selectors: Dict) -> None:
        """Salva seletores descobertos no arquivo de configuração"""
        try:
            config_path = Path("config/selectors.json")
            
            # Carregar seletores existentes
            existing_selectors = {}
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    existing_selectors = json.load(f)
            
            # Adicionar/atualizar seletores descobertos
            existing_selectors[self.platform] = selectors
            
            # Salvar arquivo atualizado
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(existing_selectors, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"💾 Seletores salvos para {self.platform}")
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar seletores: {e}")
    
    async def test_selectors(self, selectors: Dict) -> Dict[str, bool]:
        """Testa se os seletores descobertos funcionam"""
        test_results = {}
        
        for category, category_selectors in selectors.items():
            if isinstance(category_selectors, dict):
                for name, selector in category_selectors.items():
                    try:
                        element = await self.page.query_selector(selector)
                        test_results[f"{category}.{name}"] = element is not None
                    except Exception:
                        test_results[f"{category}.{name}"] = False
            else:
                try:
                    element = await self.page.query_selector(category_selectors)
                    test_results[category] = element is not None
                except Exception:
                    test_results[category] = False
        
        return test_results


# Função de teste standalone
async def test_selector_discovery():
    """Testa o sistema de descoberta de seletores"""
    from playwright.async_api import async_playwright
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        
        # Ir para Betano
        await page.goto("https://www.betano.bet.br")
        await page.wait_for_load_state('networkidle')
        
        # Descobrir seletores
        discovery = SelectorDiscovery(page, "betano")
        selectors = await discovery.discover_all_selectors()
        
        print("🔍 Seletores Descobertos:")
        for category, items in selectors.items():
            print(f"\n{category}:")
            for name, selector in items.items():
                print(f"  {name}: {selector}")
        
        # Testar seletores
        results = await discovery.test_selectors(selectors)
        print(f"\n✅ Testes: {sum(results.values())}/{len(results)} passaram")
        
        await browser.close()


if __name__ == "__main__":
    asyncio.run(test_selector_discovery())
