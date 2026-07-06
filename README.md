# Automação de Extração de Dados - IBGE SIDRA (Tabela 1209)

Este projeto contém um script automatizado desenvolvido em Python com a biblioteca **Playwright** para realizar a extração e o download de dados de população de 60 anos ou mais diretamente da plataforma **SIDRA do IBGE** (Tabela 1209).

O script navega de forma inteligente, lidando com os desafios de carregamento assíncrono do ExtJS, pop-ups de tutorial, aplicando filtros específicos de idade, unidade federativa e período, e finalmente exportando os dados em formato CSV para uma pasta local de destino.

---

## Sumário
1. [Dependências Necessárias](#-dependências-necessárias)
2. [Passo a Passo de Execução](#-passo-a-passo-de-execução)
3. [Estratégia Adotada](#-estratégia-adotada)
4. [Principais Desafios Encontrados](#-principais-desafios-encontrados)

---

## 🛠 Dependências Necessárias

Para executar esta automação, você precisará do **Python 3.8 ou superior** e das seguintes bibliotecas:

1. **Playwright**: Framework moderno de automação de testes e web scraping.
2. **Playwright Browsers**: Binários dos navegadores utilizados pelo Playwright (Chromium/Webkit/Firefox).

### Instalação das Dependências

Instale os pacotes necessários utilizando o pip:

```bash
# Instala o pacote do Playwright para Python
pip install playwright

# Instala os binários do navegador Chromium necessários para a execução
playwright install chromium
```

---

## Passo a Passo de Execução

Siga os passos abaixo para preparar e rodar a automação em seu ambiente local:

### 1. Clonar ou Salvar o Código
Crie um arquivo Python em seu ambiente de trabalho chamado `desafio_ibge_1209.py` e cole o código da automação nele.

### 2. Executar o Script
No terminal, execute o seguinte comando:

```bash
python main.py
```

### 3. Acompanhar a Execução
Durante a execução, o script abrirá o navegador Chromium (`headless=False`) e você poderá ver visualmente as seguintes etapas sendo executadas no terminal:
- Criação automática da pasta `dados/` caso ela não exista.
- Acesso à URL raiz do SIDRA (`https://sidra.ibge.gov.br/`).
- Pesquisa automática pelo código de tabela `1209`.
- Fechamento inteligente do pop-up de tutorial "Fim" (caso ele seja exibido).
- Seleção e aplicação dos filtros:
  - **Idade:** Seleção de "60 a 69 anos" e "70 anos ou mais".
  - **Recorte Territorial:** Ativação de "Federação" (Unidades da Federação).
  - **Período:** Limpeza do período padrão e seleção do primeiro ano mais recente disponível.
- Download do arquivo no formato **CSV** e fechamento de abas temporárias.
- Armazenamento do arquivo final em `dados/populacao_60mais_1209.csv`.

---

## Estratégia Adotada

A estratégia foi desenhada visando à **robustez e estabilidade**, contornando a natureza altamente dinâmica do portal SIDRA do IBGE (construído sobre ExtJS):

1. **Início pela Página Raiz**: Em conformidade estrita com as regras de extração do portal, a automação inicia sempre em `https://sidra.ibge.gov.br/` e utiliza o fluxo de busca interna em vez de acessar a URL profunda diretamente.
2. **Estabilização Pós-Carga (`networkidle` e timeouts estratégicos)**: Após a busca da tabela, o script aguarda que todas as conexões de rede cessem (`networkidle`) e faz uma pausa adicional de `3000ms`. Isso garante que todas as camadas, overlays e scripts assíncronos do ExtJS tenham terminado sua renderização.
3. **Tratamento Condicional de Overlays**: O portal SIDRA exibe um pop-up de tutorial interativo para novos acessos. O script possui um bloco `try-except` com tempo limite curto (3 segundos) para fechar o pop-up ("Fim") se ele aparecer, sem interromper o fluxo se ele não estiver presente.
4. **Filtros por Seletores Flexíveis e Cliques Forçados (`force=True`)**: 
   - Para evitar que o clique falhe por conta de elementos sobrepostos invisíveis, utiliza-se `force=True` do Playwright.
   - Rolagem automática dos elementos até a viewport ativa (`scroll_into_view_if_needed()`) antes da interação.
   - Uso de termos parciais como `"Federação"` no filtro geográfico para evitar discrepâncias entre singular e plural ("Unidades da Federação").
5. **Interceptação de Fluxo de Download Multi-Aba**: O portal inicia o download abrindo uma página temporária em branco. O script utiliza `with page.expect_download()` combinado a `with page.expect_popup()` para capturar o evento de download do arquivo de forma segura e, em seguida, fecha a aba órfã para evitar vazamento de memória.

---

## Principais Desafios Encontrados

Durante o desenvolvimento do robô, foram mapeados e superados alguns desafios técnicos importantes:

1. **Renderização Assíncrona do ExtJS**:
   - *Desafio:* O portal carrega elementos assincronamente e os botões muitas vezes não estão interativos imediatamente após o carregamento visual da página, resultando em erros de *Element Click Intercepted*.
   - *Solução:* Implementação do estado `networkidle` junto com timeouts fixos estratégicos para assegurar a renderização completa antes de cada clique relevante.

2. **Pop-up de Tutorial Flutuante**:
   - *Desafio:* O tutorial "tour" aparece de forma intermitente, cobrindo o restante da interface de filtros e bloqueando cliques da automação.
   - *Solução:* Criação de um interceptador específico com timeout ágil de 3 segundos para fechar o pop-up de forma silenciosa e resiliente.

3. **Comportamento de Download do Portal**:
   - *Desafio:* O botão de download padrão do portal SIDRA dispara uma requisição que abre uma nova aba no navegador antes de iniciar a transmissão dos bytes, o que costuma quebrar rotinas normais de download de raspadores tradicionais.
   - *Solução:* Utilização do gerenciador de contexto `page.expect_download()` em conjunto com `page.expect_popup()`, o que permitiu interceptar o fluxo binário diretamente no backend do Playwright e fechar a nova aba imediatamente.
