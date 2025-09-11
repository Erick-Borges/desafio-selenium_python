# Analisador de Popularidade de Notebooks no Mercado Livre

Este projeto consiste em um **script em Python** que realiza web scraping no Mercado Livre para coletar informações sobre notebooks, identificar os modelos mais populares e extrair suas especificações técnicas.  

O objetivo é ajudar usuários a tomar decisões de compra com base na popularidade e nas características dos produtos.

---

## Funcionalidades

1. **Busca automatizada**  
   - Pesquisa por notebooks no Mercado Livre.  
   - Aplica diferentes filtros de ordenação, como `Menor preço` e `Maior preço`.

2. **Coleta de produtos**  
   - Extrai nome e link de todos os produtos relevantes, ignorando peças e acessórios.

3. **Ranking de popularidade**  
   - Conta a frequência dos produtos encontrados.  
   - Gera o **Top 5 produtos mais populares**.

4. **Extração de especificações**  
   - Acessa a página de cada produto do Top 5.  
   - Coleta dados da tabela de especificações técnicas.  
   - Identifica a marca caso não esteja presente na tabela.

5. **Exportação para CSV**  
   - Salva todos os produtos coletados em `ranking_notebooks_mercadolivre.csv`.  
   - Salva as especificações do Top 5 em `especificacoes_top5_notebooks.csv`.

---

## Requisitos

- Python **3.8** ou superior  
- Google Chrome instalado  
- [ChromeDriver](https://chromedriver.chromium.org/downloads) compatível com a versão do seu navegador  

Bibliotecas Python necessárias:  
```bash
pip install selenium
