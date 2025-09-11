import csv
import time
from collections import Counter
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 15)
todos_os_produtos = []

def coletar_produtos_pagina_atual():
    """Coleta produtos da página atual"""
    try:
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "ol.ui-search-layout")))
        time.sleep(0.8)

        itens_na_pagina = driver.find_elements(By.CSS_SELECTOR, "li.ui-search-layout__item")
        num_itens = len(itens_na_pagina)
        print(f"Encontrados {num_itens} itens na página.")

        for i in range(num_itens):
            try:
                todos_os_cards_atuais = driver.find_elements(By.CSS_SELECTOR, "li.ui-search-layout__item")
                item_atual = todos_os_cards_atuais[i]

                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", item_atual)
                wait.until(EC.visibility_of(item_atual.find_element(By.CSS_SELECTOR, "h3 > a.poly-component__title")))

                link_element = item_atual.find_element(By.CSS_SELECTOR, "h3 > a.poly-component__title")
                link = link_element.get_attribute('href')
                nome = link_element.text.strip()

                if nome and link:
                    nome_lower = nome.lower()
                    is_peca = False

                    palavras_pecas_diretas = ['carcaça', 'conector', 'ventilador', 'dobradiça', 'reposição', 'tampa', 'inferior', 'superior', 'painel']
                    palavras_acessorios_comuns = ['capa', 'teclado', 'bateria', 'fonte', 'tela', 'base']

                    if any(palavra in nome_lower for palavra in palavras_pecas_diretas):
                        is_peca = True
                    
                    elif 'compatível' in nome_lower and any(palavra in nome_lower for palavra in palavras_acessorios_comuns):
                        is_peca = True

                    if not is_peca:
                        todos_os_produtos.append({"nome": nome, "link": link})
                        print(f"Produto adicionado: {nome}")
                    else:
                        print(f"Produto ignorado (filtro): {nome}")
                else:
                    print("Produto ignorado (nome ou link vazio).")

            except (StaleElementReferenceException, NoSuchElementException, TimeoutException):
                continue
            except Exception as e:
                print(f"Erro inesperado ao processar item {i+1}: {e}")
                continue
        print(f"Total acumulado de produtos: {len(todos_os_produtos)}")
    except TimeoutException:
        print("Página não carregou ou layout mudou.")
    except Exception as e:
        print(f"Erro geral na coleta: {e}")

def navegar_e_coletar(num_paginas):
    """Navega pelas páginas e coleta os produtos"""
    for i in range(num_paginas):
        print(f"\nColetando página {i+1} de {num_paginas}...")
        coletar_produtos_pagina_atual()
        if i < num_paginas - 1:
            try:
                botao_seguinte = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[title='Seguinte']")))
                driver.execute_script("arguments[0].click();", botao_seguinte)
                time.sleep(1)
            except TimeoutException:
                print("Botão 'Seguinte' não encontrado. Fim da navegação.")
                break
            except Exception as e:
                print(f"Erro ao ir para a próxima página: {e}")
                break

def coletar_especificacoes(url_produto, nome_produto):
    """Acessa página do produto, extrai a tabela e enriquece os dados"""
    print(f"\nAcessando produto: {url_produto}")
    driver.get(url_produto)
    especs = {}
    try:
        tabela = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "table.andes-table")))
        linhas = tabela.find_elements(By.TAG_NAME, "tr")
        for linha in linhas:
            th = linha.find_element(By.TAG_NAME, "th").text.strip()
            td = linha.find_element(By.TAG_NAME, "td").text.strip()
            if th and td:
                especs[th] = td
        print("Especificações coletadas.")
    except TimeoutException:
        print("Tabela de especificações não encontrada.")
    except Exception as e:
        print(f"Erro ao coletar especificações: {e}")
    
    if not especs.get("Marca"):
        marcas_conhecidas = ['lenovo', 'dell', 'hp', 'acer', 'asus', 'samsung', 'positivo', 'vaio', 'apple']
        nome_lower = nome_produto.lower()
        for marca in marcas_conhecidas:
            if marca in nome_lower:
                especs['Marca'] = marca.capitalize()
                print(f"Marca '{especs['Marca']}' não encontrada na tabela, mas extraída do título.")
                break
    
    return especs

def realizar_busca(termo, filtro=None):
    """Realiza a busca no site e aplica filtro se fornecido"""
    driver.get("https://www.mercadolivre.com.br/")
    driver.maximize_window()
    time.sleep(1)

    try:
        wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Entendi')]"))).click()
    except TimeoutException:
        pass

    campo_busca = wait.until(EC.presence_of_element_located((By.ID, "cb1-edit")))
    campo_busca.clear()
    campo_busca.send_keys(termo)
    campo_busca.send_keys(Keys.ENTER)
    time.sleep(1)

    if filtro:
        try:
            dropdown = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "div.ui-search-sort-filter")))
            driver.execute_script("arguments[0].click();", dropdown)
            time.sleep(1)
            
            filtro_element = wait.until(EC.element_to_be_clickable((By.XPATH, f"//li[contains(., '{filtro}')]")))
            driver.execute_script("arguments[0].click();", filtro_element)
            time.sleep(1)
            print(f"Filtro aplicado: {filtro}")
        except TimeoutException:
            print(f"Filtro '{filtro}' não encontrado. Continuando com padrão.")

    navegar_e_coletar(3)

print("\n--- INICIANDO COLETA ---")
termo_busca = "notebook"
filtros = [None, "Menor preço", "Maior preço"] 

for filtro in filtros:
    realizar_busca(termo_busca, filtro=filtro)

if todos_os_produtos:
    arquivo_geral = "ranking_notebooks_mercadolivre.csv"
    with open(arquivo_geral, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["nome", "link"])
        writer.writeheader()
        writer.writerows(todos_os_produtos)
    print(f"\nTodos os produtos salvos em '{arquivo_geral}'.")
else:
    print("Nenhum produto coletado. Encerrando.")
    driver.quit()
    exit()

nomes_produtos = [p['nome'] for p in todos_os_produtos]
ranking = Counter(nomes_produtos).most_common(5)
print("\nTop 5 produtos mais frequentes:")
for i, (nome, contagem) in enumerate(ranking):
    print(f"{i+1}. {nome} (apareceu {contagem} vezes)")

especificacoes_finais = []
links_processados = set()
for nome_produto, _ in ranking:
    for produto in todos_os_produtos:
        if produto['nome'] == nome_produto and produto['link'] not in links_processados:
            especs = coletar_especificacoes(produto['link'], nome_produto)
            if especs:
                especs['PRODUTO_NOME'] = nome_produto
                especs['PRODUTO_LINK'] = produto['link']
                especificacoes_finais.append(especs)
            links_processados.add(produto['link'])
            break

if especificacoes_finais:
    arquivo_top5 = "especificacoes_top5_notebooks.csv"
    todas_chaves = set().union(*(d.keys() for d in especificacoes_finais))
    
    colunas_ordenadas = sorted(list(todas_chaves), key=lambda x: (x not in ['PRODUTO_NOME', 'PRODUTO_LINK', 'Marca'], x))
    
    with open(arquivo_top5, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=colunas_ordenadas)
        writer.writeheader()
        writer.writerows(especificacoes_finais)
    print(f"\nEspecificações do top 5 salvas em '{arquivo_top5}'.")
else:
    print("Nenhuma especificação coletada para o top 5.")

driver.quit()
print("\nScript finalizado.")