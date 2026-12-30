# Dashboard interativo de E-commerce — Dash

Projeto de análise de dados criado a partir do arquivo `ecommerce_estatistica.csv` fornecido na atividade.

## Conteúdo

Sete gráficos interativos: **histograma** de descontos, **dispersão** preço × quantidade vendida, **mapa de calor** de correlações, **barras** de materiais, **pizza** por público, **densidade** de preços e **regressão** avaliações × vendas. Há filtros por público, temporada e material, além de indicadores-resumo.

## Executar localmente

Requisitos: Python 3.10+.

```bash
python -m venv .venv
```

Ative o ambiente virtual:

- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Depois execute:

```bash
pip install -r requirements.txt
python app.py
```

Abra **http://127.0.0.1:8050** no navegador.

## Publicar no GitHub

1. Crie um repositório no GitHub, por exemplo `dashboard-ecommerce-dash`.
2. No diretório deste projeto, execute os comandos (substitua `SEU_USUARIO`):

```bash
git init
git add .
git commit -m "Criar dashboard Dash de e-commerce"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/dashboard-ecommerce-dash.git
git push -u origin main
```

3. Envie o link do repositório à plataforma. **O GitHub armazena o código, mas não hospeda automaticamente a aplicação Dash em execução.**

## Publicar uma aplicação acessível por link

Uma opção é criar um serviço Web em [Render](https://render.com/): conecte o repositório do GitHub, escolha Python, configure o comando de instalação `pip install -r requirements.txt` e o comando de inicialização `gunicorn app:server --bind 0.0.0.0:$PORT`. O serviço fornecerá uma URL pública, conforme seu plano e configurações.

## Notas metodológicas

- `Qtd_Vendidos_Cod` foi gerada a partir de faixas de quantidade vendida e não equivale necessariamente a vendas exatas; os gráficos exibem essa ressalva.
- O gráfico de regressão usa linha de mínimos quadrados, não demonstra relação causal.
- Os dados são os fornecidos pelo exercício; o painel lê o CSV local incluído no projeto.