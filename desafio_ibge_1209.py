### Desenvolvido por Gabriel Gallate - 05/07/2026

import os
from playwright.sync_api import Playwright, sync_playwright

def run(playwright: Playwright) -> None:
    ### Configuração do diretório e arquivo de saída ###
    pasta_destino = "dados"
    os.makedirs(pasta_destino, exist_ok=True)
    caminho_arquivo = os.path.join(pasta_destino, "populacao_60mais_1209.csv")

    ### Inicia o navegador ###
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context(accept_downloads=True)
    page = context.new_page()

    try:

        ###  Acessando o site SIDRA  ###
        print("Iniciando a automação...")
        print("Acessando a página inicial do SIDRA...")
        page.goto("https://sidra.ibge.gov.br/", timeout=60000)

        ### BSUCANDO A TABELA 1209 ###
        print("Buscando a tabela 1209...")
        botao_lupa = page.locator("a[title='Pesquisa Tabela']")
        botao_lupa.wait_for(state="visible")
        botao_lupa.click()

        campo_busca = page.locator("#sidra-pesquisa-lg input").first
        campo_busca.wait_for(state="visible")
        campo_busca.fill("1209")
        campo_busca.press("Enter")

        print("Aguardando o redirecionamento direto para a tabela...")
        page.wait_for_load_state("load") 

        ### Tratamento para o ExtJS do IBGE ###
        print("Aguardando a montagem da tabela no DOM...")
        page.wait_for_load_state("networkidle") # Garante que os scripts pesados terminaram
        page.wait_for_timeout(3000) # Pausa tática para animações e overlays invisíveis sumirem

        ### TRATAMENTO DO POP-UP DE TUTORIAL ###
        print("Verificando se o pop-up de tutorial apareceu...")
        try:
            ### Tenta encontrar e fechar o botão 'Fim' em até 3 segundos ###
            botao_fim = page.get_by_role("button", name="Fim")
            botao_fim.wait_for(state="visible", timeout=3000)
            botao_fim.click()
            print("Pop-up 'Fim' fechado com sucesso!")
            page.wait_for_timeout(1000)
        except Exception:
            # Se não aparecer, continue sem quebrar o código
            print("Nenhum pop-up de tutorial detectado nesta execução.")

        ### APLICANDO FILTROS ###
        print("Configurando filtros de Idade (60 a 69 anos e 70 anos ou mais)...")
        btn_60 = page.locator("div.item-lista").filter(has_text="60 a 69 anos").locator("button.sidra-toggle").first
        btn_60.scroll_into_view_if_needed()
        btn_60.click(force=True)
        page.wait_for_timeout(500)
        
        btn_70 = page.locator("div.item-lista").filter(has_text="70 anos ou mais").locator("button.sidra-toggle").first
        btn_70.scroll_into_view_if_needed()
        btn_70.click(force=True)
        page.wait_for_timeout(500)

        print("Configurando Recorte Territorial (Unidades da Federação)...")
        btn_uf = page.locator(".item-arvore").filter(has_text="Federação").locator("button.sidra-toggle").first
        btn_uf.scroll_into_view_if_needed()
        btn_uf.click(force=True)
        page.wait_for_timeout(500)

        print("Configurando Período (Ano recente disponível)...")
        # O IBGE já costuma deixar o último ano marcado por padrão, mas deixei o primeiro da lista selecionado para garantir a exigência do desafio.
        btn_limpar = page.locator("#panel-P-collapse").get_by_role("button", name=" ")
        btn_limpar.scroll_into_view_if_needed()
        btn_limpar.click(force=True)
        page.wait_for_timeout(500)
        
        btn_ano = page.locator("#panel-P-collapse button.sidra-toggle").first
        btn_ano.scroll_into_view_if_needed()
        btn_ano.click(force=True)
        page.wait_for_timeout(1000)

        ### Download do arquivo CSV ###
        print("Abrindo menu de exportação...")
        botao_download = page.get_by_role("button", name="Download")
        botao_download.scroll_into_view_if_needed()
        botao_download.click(force=True)
        
        print("Selecionando o formato CSV...")
        combo_csv = page.get_by_role("cell", name="XLSX").get_by_role("combobox")
        combo_csv.wait_for(state="visible")
        combo_csv.select_option("br.csv")

        print("Iniciando e interceptando o download do arquivo...")
        ### Intercepta o evento de download enquanto lida com a página em branco gerada pelo site ###
        with page.expect_download(timeout=60000) as download_info:
            with page.expect_popup() as page1_info:
                page.get_by_role("link", name="Download").click(force=True)
            
            ### Fecha a aba extra inútil para manter a automação limpa ###
            page1 = page1_info.value
            page1.close()

        ### Salva o arquivo capturado no diretório mapeado ###
        download = download_info.value
        download.save_as(caminho_arquivo)
        
        print(f"Sucesso absoluto! O arquivo foi gerado em: {caminho_arquivo}")

    except Exception as e:
        print(f"Ocorreu um erro inesperado durante a execução: {e}")
    finally:
        context.close()
        browser.close()
        print("Navegador encerrado.")

if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)