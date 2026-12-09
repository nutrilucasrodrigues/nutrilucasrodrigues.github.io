# Modelo do PDF do plano alimentar (padrão do Lucas)

Mesmo layout dos PDFs da Kellen e da Débora (dez/2026): capa com a foto do Lucas, "Olá", avaliação com régua do IMC,
refeição por refeição com "Pode trocar" e "Minha meta até o retorno", substituições por grupo, orientações em cartões,
cozinha segura, lista de compras com estimativa, alerta (médico/pediatra) e "Estou aqui para te ajudar".

- `gerar_pdf.py`: gera o PDF (HTML + Chromium, fontes Inter / Inter Display).
- `logo.png` e `lucas.png`: logo e foto sem fundo da capa.

Uso:
```
pip install playwright && python3 -m playwright install chromium   # se faltar
python3 gerar_pdf.py /caminho/dados_paciente.py "/mnt/user-data/outputs/Plano alimentar - Nome.pdf"
```

**Os dados do paciente (peso, exames, avaliação) NUNCA entram neste repositório**, que é público.
O arquivo de dados fica fora daqui. Um exemplo completo do formato (variável `D`) está no projeto do Claude
"Consultório nutri Lucas", no documento `modelo-pdf/dados-exemplo.md`.

Campos de `D`: `nome`, `data_extenso`, `retorno`, `ola` (texto, nums, conteudo), `avaliacao` (intro, nums, regua, leitura,
metas, ajuda, cuidar), `refeicoes` (h, n, s, i, t), `metas`, `grupos` (nome, porção, linhas, "no plano"), `orientacoes`
(título, itens), `cozinha`, `compras` (titulo, itens, total, obs), `alerta` (opcional). Use `**texto**` para negrito.

Régua do IMC: adulto → faixas Baixo peso / Adequado / Sobrepeso / Obesidade com `pos` pelo IMC;
criança → OMS 2007 IMC/idade, `pos` = (escore-z + 3) / 6 × 100.
