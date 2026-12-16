# Site Oftalmopampa — prévia em construção

Site estático gerado a partir de um arquivo de dados único (`conteudo.json`), para
poder ser atualizado sem precisar mexer em HTML espalhado.

## Estrutura

```
previa-site-oftalmopampa/
├── index.html              ← home (gerada — não editar direto, ver abaixo)
├── conteudo.json           ← TODOS os dados editáveis (unidades, serviços, equipe)
├── build.py                ← script que gera as páginas a partir do conteudo.json
├── assets/
│   ├── styles.css          ← CSS do site (cores, fontes, layout)
│   ├── logo.png, logo-azul.png, simbolo-*.png
│   └── pelotas_clinica.jpg, pelotas02.jpg, banner.webp
├── unidades/
│   ├── index.html          ← gerada (listagem das 11 unidades)
│   └── <slug>.html         ← gerada (1 página por unidade, ex.: bage-1.html)
└── servicos/
    ├── index.html          ← gerada (listagem dos 6 serviços)
    └── <slug>.html         ← gerada (1 página por serviço)
```

## Como rodar o build (gerar as páginas)

Pré-requisito: Python 3 instalado (`python3 --version` para conferir).

No terminal, dentro desta pasta:

```
python3 build.py
```

Isso regrava `index.html`, tudo dentro de `unidades/` e tudo dentro de `servicos/`
com base no que estiver em `conteudo.json`. Rodar de novo é seguro — sempre
sobrescreve do zero a partir dos dados atuais.

## Como editar conteúdo (sem mexer em código)

Abrir `conteudo.json` em qualquer editor de texto (Bloco de Notas, VS Code, etc.)
e trocar os valores entre aspas. Depois rodar `python3 build.py` para aplicar.

Exemplos:

- **Trocar telefone/horário/convênio de uma unidade**: achar a unidade pelo
  `"slug"` (ex.: `"slug": "bage-1"`) e editar os campos `"telefone"`,
  `"horario"`, `"whatsapp"`, `"convenios"`.
- **Marcar algo como confirmado**: trocar o texto que contém "a confirmar"
  pelo dado real. O site remove automaticamente o aviso amarelo de pendência
  quando o campo não contém mais a palavra "confirmar".
- **Remover uma pendência da lista**: apagar a linha correspondente dentro de
  `"pendencias": [...]` daquela unidade.
- **Adicionar/editar um serviço**: duplicar um bloco dentro de `"servicos"`,
  ajustando `"slug"` (vira o nome do arquivo gerado), `"titulo"`, `"resumo"`
  e `"texto"`.
- **Novo médico na equipe**: adicionar `{"nome": "...", "crm": "..."}` dentro
  de `"equipe"`.

⚠️ Não editar diretamente `index.html`, nem os arquivos dentro de `unidades/`
e `servicos/` — qualquer mudança feita neles é perdida no próximo `python3
build.py`. Editar sempre `conteudo.json` (ou `assets/styles.css` para visual).

## SEO implementado

- **Canonical** em todas as páginas (evita conteúdo duplicado).
- **hreflang recíproco** entre cada página em português e sua versão em espanhol
  (home, serviços e as 7 unidades de fronteira) — é isso que faz o Google mostrar
  a versão certa pra quem pesquisa do Uruguai ou do Brasil, sem redirecionamento forçado.
- **JSON-LD (dados estruturados)**: `MedicalOrganization` na home, `MedicalClinic`
  em cada página de unidade (nome, endereço, telefone, cidade), `Physician` em
  cada médico, e `BreadcrumbList` em todas as páginas internas — ajuda o Google a
  entender e exibir melhor o site nos resultados (inclusive buscas locais por cidade).
- **Open Graph / Twitter Card** em todas as páginas (título, descrição, imagem) —
  melhora como o link aparece quando compartilhado no WhatsApp/Instagram/Facebook.
- **sitemap.xml** e **robots.txt** gerados automaticamente a cada build, com todas
  as páginas PT e ES.
- Títulos e descrições únicos por página, sempre citando a cidade (ex.: "Oftalmologia
  em Bagé/RS") — essencial pra aparecer nas buscas regionais de cada unidade.

Apenas dados **já confirmados** entram nos dados estruturados (campos "a confirmar"
são propositalmente deixados de fora do JSON-LD, mesma regra do conteúdo visível).

### O que ainda depende de ir ao ar para ficar 100% completo
- Verificar o domínio no Google Search Console e enviar o `sitemap.xml`.
- Revisar/padronizar as fichas do Google Business Profile das 11 unidades (previsto
  no escopo da proposta — depende do acesso à conta Google do grupo).
- Confirmar os dados pendentes (telefone, horário, convênios) antes de publicar,
  já que eles entram tanto no texto quanto nos dados estruturados.

## O que falta antes de publicar

- Confirmar com a clínica todos os campos marcados como "a confirmar" no site
  (aparecem com destaque amarelo nas páginas das unidades).
- Diferenciação pública entre as 3 unidades de Bagé.
- Fotos reais de cada unidade e da equipe médica.
- Versão em espanhol (`/es`) — ainda não iniciada.
- Depois de tudo confirmado e revisado: publicar em domínio de teste antes de
  migrar para `oftalmopampa.com.br`.

## Visualizar localmente

Abrir `index.html` direto no navegador já funciona (não precisa de servidor).
Para navegação mais parecida com o site no ar, pode rodar um servidor local:

```
python3 -m http.server 8000
```

e acessar `http://localhost:8000` no navegador.
