# -*- coding: utf-8 -*-
"""
Build do site Oftalmopampa.
Le conteudo.json e gera as paginas estaticas (PT + ES) com SEO tecnico
(canonical, hreflang, JSON-LD, sitemap.xml, robots.txt).

Para atualizar horario/telefone/convenio/etc: editar conteudo.json e rodar:
    python3 build.py
"""
import json, os, re, glob, datetime, unicodedata

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "public")
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(BASE, "conteudo.json"), encoding="utf-8") as f:
    D = json.load(f)

DOMINIO = "https://" + D["site"]["dominio"] + "/"
HOJE = datetime.date.today().isoformat()

ICONES = {
    "olho": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2 12s3.8-6.5 10-6.5S22 12 22 12s-3.8 6.5-10 6.5S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></svg>',
    "exame": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="11" cy="11" r="7"/><path d="M11 8v3l2 2M21 21l-4.3-4.3"/></svg>',
    "catarata": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="9" cy="12" r="6.2"/><circle cx="15" cy="12" r="6.2"/></svg>',
    "glaucoma": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.2"/><circle cx="12" cy="12" r=".7" fill="currentColor" stroke="none"/></svg>',
    "retina": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M12 3c3.5 4 6 7.2 6 10.4a6 6 0 1 1-12 0C6 10.2 8.5 7 12 3Z"/></svg>',
    "refrativa": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4 4v4M4 4h4M20 4v4M20 4h-4M4 20v-4M4 20h4M20 20v-4M20 20h-4"/><circle cx="12" cy="12" r="2.6"/></svg>',
}

UI = {
    "pt": {
        "servicos": "Serviços", "unidades": "Unidades", "equipe": "Equipe médica", "especialidades": "Especialidades",
        "agendar_whats": "Agendar pelo WhatsApp", "encontre_unidade": "Encontre sua unidade",
        "footer_desc": "Oftalmologia no interior do Rio Grande do Sul há mais de 40 anos — consultas, exames e cirurgias em 11 unidades.",
        "footer_matriz": "Matriz — Pelotas/RS",
        "footer_endereco": "Rua Três de Maio, 1002 · Centro", "footer_horario": "Seg a sex, das 7h30 às 18h",
        "footer_agendamento": "Agendamento pelo WhatsApp da sua unidade, direto na página dela aqui no site.",
        "direitos": "todos os direitos reservados", "inicio": "Início",
        "pendencias_titulo": "⚠ Pendências a confirmar com a clínica",
        "ver_unidade": "Ver unidade →", "agendar_consulta": "Agendar consulta",
        "troca_idioma_label": "Español", "troca_idioma_sem_par": "Frontera · ES",
    },
    "es": {
        "servicos": "Servicios", "unidades": "Unidades", "equipe": "Equipo médico",
        "agendar_whats": "Agendar por WhatsApp", "encontre_unidade": "Encontrá tu unidad",
        "footer_desc": "Oftalmología en el interior de Rio Grande do Sul hace más de 40 años — consultas, estudios y cirugías, también para pacientes de Uruguay.",
        "footer_matriz": "Casa matriz — Pelotas/RS",
        "footer_endereco": "Rua Três de Maio, 1002 · Centro", "footer_horario": "Lun a vie, de 7h30 a 18h",
        "footer_agendamento": "Agendá por WhatsApp con tu unidad, directo en su página acá en el sitio.",
        "direitos": "todos los derechos reservados", "inicio": "Inicio",
        "pendencias_titulo": "⚠ Pendientes a confirmar con la clínica",
        "ver_unidade": "Ver unidad →", "agendar_consulta": "Agendar consulta",
        "troca_idioma_label": "Português", "troca_idioma_sem_par": "Português",
    },
}


def agrupar_por_cidade(unidades=None):
    unidades = unidades if unidades is not None else D["unidades"]
    grupos = {}
    for u in unidades:
        grupos.setdefault(u["cidade"], []).append(u)
    ordem = []
    for u in unidades:
        if u["cidade"] not in ordem:
            ordem.append(u["cidade"])
    return [(c, grupos[c]) for c in ordem]


def limpar_para_schema(txt):
    """Remove anotacoes entre parenteses e devolve None se o dado ainda nao foi confirmado."""
    if not txt:
        return None
    t = str(txt)
    if "confirmar" in t.lower():
        # ainda assim pode ter uma parte util antes do parenteses de ressalva
        t_sem_parenteses = re.sub(r"\s*\([^)]*\)", "", t).strip()
        if not t_sem_parenteses or "confirmar" in t_sem_parenteses.lower():
            return None
        return t_sem_parenteses
    return re.sub(r"\s*\([^)]*\)", "", t).strip()


def jsonld_tag(obj):
    return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'


def organizacao_jsonld(idioma="pt"):
    matriz = next(u for u in D["unidades"] if u["matriz"])
    obj = {
        "@context": "https://schema.org",
        "@type": "MedicalOrganization",
        "name": "Oftalmopampa",
        "url": DOMINIO + ("es/" if idioma == "es" else ""),
        "logo": DOMINIO + "assets/logo.png",
        "image": DOMINIO + "assets/banner.webp",
        "medicalSpecialty": "https://schema.org/Ophthalmic",
        "sameAs": [f"https://www.instagram.com/{D['site']['instagram'].lstrip('@')}/"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": limpar_para_schema(matriz["endereco"]) or matriz["endereco"],
            "addressLocality": "Pelotas", "addressRegion": "RS", "addressCountry": "BR",
        },
    }
    return jsonld_tag(obj)


def local_business_jsonld(u, caminho_canonico, idioma="pt"):
    obj = {
        "@context": "https://schema.org",
        "@type": "MedicalClinic",
        "name": f"Oftalmopampa — {u['nome']}",
        "url": DOMINIO + caminho_canonico,
        "medicalSpecialty": "https://schema.org/Ophthalmic",
        "areaServed": u["cidade"],
        "parentOrganization": {"@type": "MedicalOrganization", "name": "Oftalmopampa", "url": DOMINIO},
        "address": {
            "@type": "PostalAddress",
            "streetAddress": limpar_para_schema(u["endereco"]) or u["endereco"],
            "addressLocality": u["cidade"], "addressRegion": "RS", "addressCountry": "BR",
        },
        "inLanguage": "es" if idioma == "es" else "pt-BR",
    }
    tel = limpar_para_schema(u.get("telefone"))
    if tel:
        obj["telephone"] = tel
    return jsonld_tag(obj)


def breadcrumb_jsonld(itens):
    """itens: lista de (label, caminho_relativo_ou_None)"""
    lista = []
    for i, (label, caminho) in enumerate(itens, start=1):
        entrada = {"@type": "ListItem", "position": i, "name": label}
        entrada["item"] = DOMINIO + (caminho if caminho is not None else "")
        lista.append(entrada)
    return jsonld_tag({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": lista})


def physician_jsonld(m, caminho_canonico):
    obj = {
        "@context": "https://schema.org",
        "@type": "Physician",
        "name": m["nome"],
        "url": DOMINIO + caminho_canonico,
        "worksFor": {"@type": "MedicalOrganization", "name": "Oftalmopampa", "url": DOMINIO},
        "medicalSpecialty": "https://schema.org/Ophthalmic",
    }
    if m.get("foto"):
        obj["image"] = DOMINIO + m["foto"].replace("../", "")
    if m.get("crm") and "confirmar" not in m["crm"].lower():
        obj["identifier"] = m["crm"]
    return jsonld_tag(obj)


def header(rel, ativo="", idioma="pt", alt_href=None):
    u = UI[idioma]

    def cls(nome):
        return ' class="ativo"' if nome == ativo else ""

    if alt_href:
        troca = f'<a href="{alt_href}">{u["troca_idioma_label"]}</a>'
    else:
        troca = f'<a href="{rel}index.html#fronteira">{u["troca_idioma_sem_par"]}</a>'

    return f'''<header>
  <div class="nav">
    <a href="{rel}index.html"><img src="{rel}assets/logo.png" alt="Oftalmopampa"></a>
    <nav>
      {'<a href="' + rel + 'especialidades/index.html"' + cls("especialidades") + '>' + u.get("especialidades","Especialidades") + '</a>' if idioma == "pt" else ""}
      <a href="{rel}servicos/index.html"{cls("servicos")}>{u["servicos"]}</a>
      <a href="{rel}unidades/index.html"{cls("unidades")}>{u["unidades"]}</a>
      <a href="{rel}equipe/index.html"{cls("equipe")}>{u["equipe"]}</a>
      {troca}
    </nav>
    <a class="btn btn-whats" href="{rel}unidades/index.html">{u["agendar_whats"]}</a>
  </div>
</header>'''


def footer(rel, idioma="pt"):
    u = UI[idioma]
    if idioma == "es":
        unidades_fronteira = [x for x in D["unidades"] if x.get("fronteira")]
        grupos = agrupar_por_cidade(unidades_fronteira)
        unid_items = ""
        for cidade, lista in grupos:
            alvo = lista[0]
            unid_items += f'<li><a href="{rel}unidades/{alvo["slug"]}.html">{cidade}</a></li>'
        servicos_items = "".join(
            f'<li><a href="{rel}servicos/{s["slug"]}.html">{s["es"]["titulo"]}</a></li>' for s in D["servicos"]
        )
    else:
        grupos = agrupar_por_cidade()
        unid_items = ""
        for cidade, lista in grupos:
            alvo = next((x for x in lista if x.get("matriz")), lista[0])
            unid_items += f'<li><a href="{rel}unidades/{alvo["slug"]}.html">{cidade}</a></li>'
        servicos_items = "".join(
            f'<li><a href="{rel}servicos/{s["slug"]}.html">{s["titulo"]}</a></li>' for s in D["servicos"]
        )

    return f'''<footer>
  <div class="wrap">
    <div class="rodape-grade">
      <div class="rodape-col rodape-marca">
        <img src="{rel}assets/logo.png" alt="Oftalmopampa">
        <p>{u["footer_desc"]}</p>
        <p class="rodape-insta">{D["site"]["instagram"]}</p>
      </div>
      <div class="rodape-col">
        <b>{u["servicos"]}</b>
        <ul>{servicos_items}</ul>
      </div>
      <div class="rodape-col">
        <b>{u["unidades"]}</b>
        <ul>{unid_items}</ul>
      </div>
      <div class="rodape-col">
        <b>{u["footer_matriz"]}</b>
        <ul>
          <li>{u["footer_endereco"]}</li>
          <li>{u["footer_horario"]}</li>
          <li>{u["footer_agendamento"]}</li>
        </ul>
      </div>
    </div>
    <div class="rodape-base">© {D["site"]["dominio"]} — {u["direitos"]}</div>
  </div>
</footer>
<div class="previa-tag">PRÉVIA — EM CONSTRUÇÃO</div>'''


def pagina(titulo, descricao, rel, corpo, ativo="", idioma="pt", caminho="", alt_caminho=None, jsonld=None):
    canonical = DOMINIO + caminho
    html_lang = "es-UY" if idioma == "es" else "pt-BR"
    og_locale = "es_UY" if idioma == "es" else "pt_BR"

    hreflang_tags = ""
    if alt_caminho is not None:
        pt_path, es_path = (caminho, alt_caminho) if idioma == "pt" else (alt_caminho, caminho)
        hreflang_tags = (
            f'<link rel="alternate" hreflang="pt-BR" href="{DOMINIO}{pt_path}">\n'
            f'<link rel="alternate" hreflang="es" href="{DOMINIO}{es_path}">\n'
            f'<link rel="alternate" hreflang="es-UY" href="{DOMINIO}{es_path}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{DOMINIO}{pt_path}">'
        )

    jsonld_html = ("\n" + "\n".join(jsonld)) if jsonld else ""

    return f'''<!DOCTYPE html>
<html lang="{html_lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{titulo}</title>
<meta name="description" content="{descricao}">
<link rel="icon" type="image/x-icon" href="{rel}assets/favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="{rel}assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="{rel}assets/favicon-16.png">
<link rel="apple-touch-icon" href="{rel}assets/apple-touch-icon.png">
<link rel="canonical" href="{canonical}">
{hreflang_tags}
<meta property="og:type" content="website">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descricao}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{og_locale}">
<meta property="og:site_name" content="Oftalmopampa">
<meta property="og:image" content="{DOMINIO}assets/banner.webp">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{rel}assets/styles.css">
{jsonld_html}
</head>
<body>
{{HEADER}}
<main>
{corpo}
</main>
{{FOOTER}}
</body>
</html>'''


def whatsapp_link(whatsapp):
    if not whatsapp or "confirmar" in whatsapp.lower():
        return None
    digits = re.sub(r"\D", "", whatsapp)
    if not digits:
        return None
    if not digits.startswith("55"):
        digits = "55" + digits
    return f"https://wa.me/{digits}"


def tel_link(telefone):
    digits = re.sub(r"\D", "", telefone or "")
    return f"tel:+55{digits}" if digits else "#"


def campo(valor):
    if not valor or "confirmar" in str(valor).lower():
        base = valor if valor else "A confirmar"
        return f'<span class="pendente">{base}</span>'
    return valor


def slugify_simples(txt):
    txt = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode("ascii")
    txt = re.sub(r"[^a-zA-Z0-9]+", "-", txt).strip("-").lower()
    return txt


def lista_convenios(texto):
    """Quebra a string de convenios em itens, ou retorna None se for texto livre/pendente."""
    if not texto:
        return None
    t = str(texto).strip()
    if "confirmar" in t.lower() or "—" in t or "-" in t and "sem convênios" in t.lower():
        return None
    partes = [p.strip() for p in re.split(r",\s*", t) if p.strip()]
    if not partes:
        return None
    ultimo = partes[-1]
    for sep in (" e ", " y "):
        if sep in ultimo:
            sub = [s.strip() for s in ultimo.split(sep) if s.strip()]
            partes = partes[:-1] + sub
            break
    return partes


def convenios_html(texto):
    """Renderiza convenios como chips quando possivel; senao cai no campo() (pendente/texto livre), sempre dentro de um <span>."""
    itens = lista_convenios(texto)
    if not itens:
        return f'<span>{campo(texto)}</span>'
    chips = "".join(f'<span class="chip">{item}</span>' for item in itens)
    return f'<div class="convenios-chips">{chips}</div>'


def card_cidade(cidade, lista, rel="", rotulo_link="Ver endereço, horário e WhatsApp →"):
    """Card unico (mesmo layout) para uma cidade, com 1 ou mais unidades, sempre mostrando o endereco de cada uma."""
    linhas = ""
    for u in lista:
        subtitulo = f'<strong>{u["rotulo"]}</strong>' if len(lista) > 1 else ""
        linhas += (
            f'<div class="unidade-mini">'
            f'<div class="unidade-mini-info">{subtitulo}<p>{u["endereco"]}</p></div>'
            f'<a class="unidade-mini-link" href="{rel}{u["slug"]}.html">{rotulo_link}</a>'
            f'</div>'
        )
    contagem = f'<span class="contagem">· {len(lista)} unidades</span>' if len(lista) > 1 else ""
    return f'<div class="card-cidade"><h3>{cidade} {contagem}</h3>{linhas}</div>'


def montar_pagina(titulo, descricao, rel, corpo, ativo, idioma, caminho, alt_caminho, jsonld, alt_href_nav):
    html = pagina(titulo, descricao, rel, corpo, ativo, idioma, caminho, alt_caminho, jsonld)
    html = html.replace("{HEADER}", header(rel, ativo, idioma, alt_href_nav))
    html = html.replace("{FOOTER}", footer(rel, idioma))
    return html


def avatar_bloco(m, grande=False):
    if m.get("foto"):
        cls = "ava-foto-grande" if grande else "ava-foto"
        return f'<img class="{cls}" src="{m["foto"]}" alt="{m["nome"]}">'
    iniciais = "".join(p[0] for p in m["nome"].split() if p[0].isupper())[:2]
    cls = "ava ava-grande" if grande else "ava"
    return f'<div class="{cls}">{iniciais}</div>'


def montar_slides_diferenciais():
    partes = []
    for item in D.get("diferenciais", []):
        if item["tipo"] == "foto":
            partes.append(
                f'<div class="carrossel-slide foto"><img src="{item["imagem"]}" alt="{item["titulo"]}" loading="lazy">'
                f'<div class="legenda"><h3>{item["titulo"]}</h3><p>{item["texto"]}</p></div></div>'
            )
        elif item["tipo"] == "pendencia":
            partes.append(
                f'<div class="carrossel-slide pendencia"><span class="marcador">Em breve</span>'
                f'<h3>{item["titulo"]}</h3><p>{item["texto"]}</p></div>'
            )
        else:
            partes.append(f'<div class="carrossel-slide"><h3>{item["titulo"]}</h3><p>{item["texto"]}</p></div>')
    return "".join(partes)


CARROSSEL_SCRIPT = '''<script>
(function(){
  const pista = document.getElementById('carrossel-diferenciais');
  if(!pista) return;
  const prev = document.querySelector('.carrossel-prev');
  const next = document.querySelector('.carrossel-next');
  const pontosWrap = document.getElementById('carrossel-pontos');
  const slides = Array.from(pista.children);
  slides.forEach((_, i) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', 'Ir para o slide ' + (i+1));
    if(i===0) b.className='ativo';
    b.addEventListener('click', () => pista.scrollTo({left: slides[i].offsetLeft - 24, behavior:'smooth'}));
    pontosWrap.appendChild(b);
  });
  function atualizarPontos(){
    const centro = pista.scrollLeft;
    let idx = 0, menor = Infinity;
    slides.forEach((s,i)=>{ const d = Math.abs(s.offsetLeft - centro); if(d<menor){menor=d; idx=i;} });
    Array.from(pontosWrap.children).forEach((b,i)=> b.className = i===idx? 'ativo':'');
  }
  pista.addEventListener('scroll', () => { clearTimeout(pista._t); pista._t = setTimeout(atualizarPontos, 80); });
  if(prev) prev.addEventListener('click', () => pista.scrollBy({left:-324, behavior:'smooth'}));
  if(next) next.addEventListener('click', () => pista.scrollBy({left:324, behavior:'smooth'}));
})();
</script>'''


CARDS_CLICK_SCRIPT = '''<script>
document.querySelectorAll('.unid[data-href]').forEach(function(card){
  card.addEventListener('click', function(e){
    if(e.target.closest('a')) return;
    window.location.href = card.getAttribute('data-href');
  });
});
</script>'''


NUMEROS_SCRIPT = '''<script>
(function(){
  var els = document.querySelectorAll('.numero b[data-contar]');
  if(!els.length) return;
  var reduzMovimento = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function anima(el){
    var alvo = parseInt(el.getAttribute('data-contar'), 10);
    var sufixo = el.getAttribute('data-sufixo') || '';
    if(reduzMovimento){ el.textContent = alvo + sufixo; return; }
    var duracao = 1400;
    var inicio = performance.now();
    function passo(agora){
      var p = Math.min((agora - inicio) / duracao, 1);
      var valor = Math.round(alvo * (1 - Math.pow(1 - p, 3)));
      el.textContent = valor + sufixo;
      if(p < 1) requestAnimationFrame(passo);
    }
    requestAnimationFrame(passo);
  }
  var obs = new IntersectionObserver(function(entries){
    entries.forEach(function(e){
      if(e.isIntersecting && !e.target.dataset.animado){
        e.target.dataset.animado = '1';
        anima(e.target);
      }
    });
  }, {threshold: 0.4});
  els.forEach(function(el){ obs.observe(el); });
})();
</script>'''


# ============================================================
#  PT — paginas principais
# ============================================================

def gerar_home():
    numeros_html = "".join(
        f'<div class="numero"><b data-contar="{n["contar"]}" data-sufixo="{n["sufixo"]}">0{n["sufixo"]}</b><span>{n["label"]}</span></div>'
        for n in D["numeros"]
    )
    servicos_html = "".join(
        f'<a class="card" href="servicos/{s["slug"]}.html"><div class="ico">{ICONES[s["icone"]]}</div>'
        f'<h3>{s["titulo"]}</h3><p>{s["resumo"]}</p></a>' for s in D["servicos"]
    )

    grupos = agrupar_por_cidade()
    cards_unid = ""
    for cidade, lista in grupos:
        if any(x["matriz"] for x in lista):
            matriz = next(x for x in lista if x["matriz"])
            sublinks = "".join(f'<a href="unidades/{x["slug"]}.html">{x["rotulo"]} →</a>' for x in lista)
            cards_unid += f'''<div class="unid destaque" data-href="unidades/{matriz["slug"]}.html">
        <img src="assets/pelotas02.jpg" alt="Instituto de Olhos Oftalmopampa — Pelotas">
        <div>
          <h3>{cidade}</h3>
          <p>{matriz["endereco"]}<br>{matriz["horario"]}</p>
          <div class="sublinks-destaque">{sublinks}</div>
        </div>
      </div>'''
        elif len(lista) > 1:
            principal = lista[0]
            sublinks = "".join(f'<li><a href="unidades/{x["slug"]}.html">{x["rotulo"]} →</a></li>' for x in lista)
            cards_unid += (
                f'<div class="unid unid-multi" data-href="unidades/{principal["slug"]}.html">'
                f'<h3>{cidade}</h3><p>{len(lista)} unidades na cidade</p><ul class="sublinks">{sublinks}</ul></div>'
            )
        else:
            x = lista[0]
            cards_unid += (
                f'<a class="unid" href="unidades/{x["slug"]}.html">'
                f'<h3>{cidade}</h3><p>{x["nome"]}</p><span class="unid-link">Ver unidade →</span></a>'
            )

    def avatar_html(m):
        if m.get("foto"):
            return f'<img class="ava-foto" src="{m["foto"]}" alt="{m["nome"]}">'
        iniciais = "".join(p[0] for p in m["nome"].split() if p[0].isupper())[:2]
        return f'<div class="ava">{iniciais}</div>'

    equipe_html = "".join(
        f'<a class="med" href="equipe/{m["slug"]}.html">{avatar_html(m)}'
        f'<div><h3>{m["nome"]}</h3><p>Oftalmologista · {m["crm"]}</p></div></a>'
        for m in D["equipe"]
    )

    cidades_unicas_fronteira = []
    for u in D["unidades"]:
        if u["fronteira"] and u["cidade"] not in cidades_unicas_fronteira:
            cidades_unicas_fronteira.append(u["cidade"])
    cidades_fronteira = "".join(f'<span>{c}</span>' for c in cidades_unicas_fronteira)
    diferenciais_html = montar_slides_diferenciais()

    corpo = f'''
<div class="hero">
  <div class="wrap hero-grade">
    <div class="hero-texto">
      <span class="selo">Oftalmologia no Rio Grande do Sul</span>
      <h1>Cuidando da sua visão há <em>mais de 40 anos</em></h1>
      <p>Consultas, exames e cirurgias com especialistas e alta tecnologia — perto de você, em 11 unidades no interior do RS.</p>
      <div class="acoes">
        <a class="btn btn-whats" href="unidades/index.html">Agendar pelo WhatsApp</a>
        <a class="btn btn-claro" href="unidades/index.html">Encontre sua unidade</a>
      </div>
    </div>
    <div class="hero-foto">
      <img class="hero-marca-agua" src="assets/simbolo-branco.png" alt="">
      <img class="hero-foto-img" src="assets/pelotas02.jpg" alt="Instituto de Olhos Oftalmopampa — Pelotas">
    </div>
  </div>
</div>

<div class="numeros-flutua"><div class="wrap"><div class="numeros"><div class="linha">{numeros_html}</div></div></div></div>

<section id="servicos">
  <div class="wrap">
    <div class="kicker">Nossos serviços</div>
    <h2>Tudo para a saúde dos seus olhos, em um só lugar</h2>
    <p class="sub">Da consulta de rotina às cirurgias, com diagnóstico por imagem e equipe especializada em cada área.</p>
    <div class="grade">{servicos_html}</div>
  </div>
</section>

<section id="unidades" class="unidades-sec">
  <div class="wrap">
    <div class="kicker">Nossas unidades</div>
    <h2>Escolha a unidade e chame no WhatsApp</h2>
    <p class="sub">Endereço, horários e agendamento direto — sem precisar ligar.</p>
    <div class="unid-grade">{cards_unid}</div>
  </div>
</section>

<section class="carrossel-sec"><div class="wrap">
  <div class="carrossel-cabecalho">
    <div>
      <div class="kicker">Diferenciais</div>
      <h2>O que torna a Oftalmopampa diferente</h2>
      <p class="sub">Tradição, tecnologia e equipe — com espaço reservado para as conquistas que a clínica quiser destacar.</p>
    </div>
    <div class="carrossel-nav">
      <button class="carrossel-prev" aria-label="Anterior">&#8249;</button>
      <button class="carrossel-next" aria-label="Próximo">&#8250;</button>
    </div>
  </div>
  <div class="carrossel-pista" id="carrossel-diferenciais">{diferenciais_html}</div>
  <div class="carrossel-pontos" id="carrossel-pontos"></div>
</div></section>

<section id="fronteira" class="fronteira">
  <div class="wrap">
    <div class="kicker">Frontera · Uruguay</div>
    <h2>¿Vivís en Uruguay? Te atendemos en la frontera</h2>
    <p>Muchos pacientes uruguayos ya se atienden con nosotros. Ahora, con información en español y atención por WhatsApp internacional (+55), agendar tu consulta es mucho más simple.</p>
    <div class="cidades">{cidades_fronteira}</div>
    <a class="btn btn-whats" href="es/index.html">Ver sitio en español →</a>
  </div>
</section>

<section id="equipe">
  <div class="wrap">
    <div class="kicker">Equipe médica</div>
    <h2>Especialistas que você conhece e confia</h2>
    <p class="sub">Corpo clínico com formação nas principais instituições do país. Clique em um médico para ver mais detalhes.</p>
    <div class="equipe-grade">{equipe_html}</div>
    <p class="sub" style="margin-top:26px"><a href="equipe/index.html" style="color:var(--azul);font-weight:700;text-decoration:none">Ver equipe completa →</a></p>
  </div>
</section>
{CARROSSEL_SCRIPT}
{CARDS_CLICK_SCRIPT}
{NUMEROS_SCRIPT}
'''
    jsonld = [
        organizacao_jsonld("pt"),
        breadcrumb_jsonld([("Início", "")]),
    ]
    html = montar_pagina(
        "Oftalmopampa | Oftalmologia no RS — Consultas e exames",
        "Oftalmologia há mais de 40 anos no interior do RS: consultas, exames e cirurgias em 11 unidades, de Pelotas à fronteira com o Uruguai.",
        "", corpo, ativo="home", idioma="pt", caminho="", alt_caminho="es/index.html",
        jsonld=jsonld, alt_href_nav="es/index.html",
    )
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def gerar_unidades():
    out_dir = os.path.join(OUT, "unidades")
    os.makedirs(out_dir, exist_ok=True)

    grupos = agrupar_por_cidade()
    cards = "".join(card_cidade(cidade, lista) for cidade, lista in grupos)

    corpo_lista = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Início</a> / Unidades</div>
  <h1>Nossas 11 unidades no Rio Grande do Sul</h1>
  <p>Escolha a cidade mais perto de você para ver endereço, horário, convênios e agendar pelo WhatsApp.</p>
</div></div>
<section><div class="wrap">
  <div class="lista-unidades-grade">{cards}</div>
</div></section>
'''
    jsonld = [breadcrumb_jsonld([("Início", ""), ("Unidades", "unidades/index.html")])]
    html = montar_pagina(
        "Unidades — Oftalmopampa", "Endereço, horários e WhatsApp de todas as unidades Oftalmopampa no RS.",
        "../", corpo_lista, ativo="unidades", idioma="pt", caminho="unidades/index.html",
        alt_caminho="es/unidades/index.html", jsonld=jsonld, alt_href_nav="../es/unidades/index.html",
    )
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    fronteira_slugs = {u["slug"] for u in D["unidades"] if u["fronteira"]}

    for u in D["unidades"]:
        wa = whatsapp_link(u["whatsapp"])
        tel = tel_link(u["telefone"])
        botao_wa = f'<a class="btn btn-whats" href="{wa}" target="_blank" rel="noopener">Agendar pelo WhatsApp</a>' if wa else \
            f'<span class="btn btn-whats" style="opacity:.55;cursor:not-allowed" title="WhatsApp a confirmar">WhatsApp a confirmar</span>'
        pendencias = u.get("pendencias", [])
        pend_html = ""
        if pendencias:
            itens = "".join(f"<li>{p}</li>" for p in pendencias)
            pend_html = f'<div class="pendencias-box"><h3>⚠ Pendências a confirmar com a clínica</h3><ul>{itens}</ul></div>'

        caminho = f'unidades/{u["slug"]}.html'
        alt_caminho = f'es/unidades/{u["slug"]}.html' if u["slug"] in fronteira_slugs else None
        alt_href_nav = f'../es/unidades/{u["slug"]}.html' if alt_caminho else None

        corpo = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Início</a> / <a href="index.html">Unidades</a> / {u["cidade"]}</div>
  <h1>{u["nome"]}</h1>
  <p>{u["endereco"]}</p>
</div></div>
<section><div class="wrap">
  <div class="ficha">
    <div class="ficha-bloco">
      <h3>Informações da unidade</h3>
      <div class="ficha-linha"><b>Endereço</b><span>{campo(u["endereco"])}</span></div>
      <div class="ficha-linha"><b>Horário</b><span>{campo(u["horario"])}</span></div>
      <div class="ficha-linha"><b>Telefone</b><span><a href="{tel}">{u["telefone"]}</a></span></div>
      <div class="ficha-linha"><b>WhatsApp</b><span>{campo(u["whatsapp"])}</span></div>
      <div class="ficha-linha ficha-linha-convenios"><b>Convênios</b>{convenios_html(u["convenios"])}</div>
    </div>
    <div class="ficha-bloco">
      <h3>Agendar consulta</h3>
      <p class="sub" style="margin-bottom:18px">Fale direto com a unidade de {u["cidade"]} pelo WhatsApp.</p>
      {botao_wa}
    </div>
  </div>
  <div class="ficha-bloco" style="margin-top:20px">
    <h3>Procedimentos e especialidades realizados</h3>
    <p class="sub" style="margin-bottom:14px">Esta unidade faz parte da rede Oftalmopampa e realiza os procedimentos abaixo (padrão em todas as unidades):</p>
    <div class="procedimentos-links">{"".join(f'<a href="../especialidades/index.html#{slugify_simples(cat["titulo"])}">{cat["titulo"]} →</a>' for cat in D["especialidades"])}</div>
  </div>
  {pend_html}
</div></section>
'''
        jsonld = [
            local_business_jsonld(u, caminho, "pt"),
            breadcrumb_jsonld([("Início", ""), ("Unidades", "unidades/index.html"), (u["cidade"], caminho)]),
        ]
        html = montar_pagina(
            f'{u["nome"]} — Oftalmopampa {u["cidade"]}',
            f'Oftalmologia em {u["cidade"]}/RS: endereço, horários e agendamento da unidade {u["nome"]}.',
            "../", corpo, ativo="unidades", idioma="pt", caminho=caminho,
            alt_caminho=alt_caminho, jsonld=jsonld, alt_href_nav=alt_href_nav,
        )
        with open(os.path.join(out_dir, f'{u["slug"]}.html'), "w", encoding="utf-8") as f:
            f.write(html)


def gerar_servicos():
    out_dir = os.path.join(OUT, "servicos")
    os.makedirs(out_dir, exist_ok=True)

    cards = "".join(
        f'<a class="card" href="{s["slug"]}.html"><div class="ico">{ICONES[s["icone"]]}</div><h3>{s["titulo"]}</h3><p>{s["resumo"]}</p></a>'
        for s in D["servicos"]
    )
    corpo_lista = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Início</a> / Serviços</div>
  <h1>Consultas, exames e cirurgias</h1>
  <p>Tudo para a saúde dos seus olhos, com diagnóstico por imagem e equipe especializada em cada área.</p>
</div></div>
<section><div class="wrap"><div class="grade">{cards}</div></div></section>
'''
    jsonld = [breadcrumb_jsonld([("Início", ""), ("Serviços", "servicos/index.html")])]
    html = montar_pagina(
        "Serviços — Oftalmopampa", "Oftalmologia geral, exames, cirurgia de catarata, refrativa, glaucoma e retina.",
        "../", corpo_lista, ativo="servicos", idioma="pt", caminho="servicos/index.html",
        alt_caminho="es/servicos/index.html", jsonld=jsonld, alt_href_nav="../es/servicos/index.html",
    )
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    for s in D["servicos"]:
        caminho = f'servicos/{s["slug"]}.html'
        corpo = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Início</a> / <a href="index.html">Serviços</a> / {s["titulo"]}</div>
  <h1>{s["titulo"]}</h1>
</div></div>
<section><div class="wrap">
  <p class="sub" style="font-size:17px;max-width:720px">{s["texto"]}</p>
  <div class="pendencias-box" style="margin-top:32px">
    <h3>⚠ Pendente</h3>
    <ul><li>Confirmar em quais unidades este procedimento é realizado, para linkar direto para a unidade certa.</li></ul>
  </div>
  <p class="sub" style="margin-top:28px">Quer agendar? <a href="../unidades/index.html" style="color:var(--azul);font-weight:700">Encontre a unidade mais perto de você</a>.</p>
</div></section>
'''
        jsonld = [breadcrumb_jsonld([("Início", ""), ("Serviços", "servicos/index.html"), (s["titulo"], caminho)])]
        html = montar_pagina(
            f'{s["titulo"]} — Oftalmopampa', s["resumo"], "../", corpo, ativo="servicos", idioma="pt",
            caminho=caminho, alt_caminho=f'es/servicos/{s["slug"]}.html', jsonld=jsonld,
            alt_href_nav=f'../es/servicos/{s["slug"]}.html',
        )
        with open(os.path.join(out_dir, f'{s["slug"]}.html'), "w", encoding="utf-8") as f:
            f.write(html)


def gerar_especialidades():
    out_dir = os.path.join(OUT, "especialidades")
    os.makedirs(out_dir, exist_ok=True)

    icones_por_categoria = ["olho", "exame", "catarata"]
    secoes = "".join(
        f'''<div class="secao-especialidade" id="{slugify_simples(cat["titulo"])}">
      <div class="secao-especialidade-titulo"><div class="ico">{ICONES[icones_por_categoria[i % len(icones_por_categoria)]]}</div><h2>{cat["titulo"]}</h2></div>
      <div class="itens-especialidade-grade">{"".join(f'<a class="item-especialidade" href="../unidades/index.html">{item}</a>' for item in cat["itens"])}</div>
    </div>'''
        for i, cat in enumerate(D["especialidades"])
    )
    corpo = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Início</a> / Especialidades</div>
  <h1>Especialidades e procedimentos</h1>
  <p>Tudo o que tratamos, examinamos e operamos — organizado por área, para você encontrar rápido o que precisa.</p>
</div></div>
<section><div class="wrap">
  {secoes}
  <p class="sub" style="margin-top:40px">Não sabe por onde começar? <a href="../unidades/index.html" style="color:var(--azul);font-weight:700">Encontre a unidade mais perto de você</a> e agende uma consulta.</p>
</div></section>
'''
    jsonld = [breadcrumb_jsonld([("Início", ""), ("Especialidades", "especialidades/index.html")])]
    html = montar_pagina(
        "Especialidades e procedimentos — Oftalmopampa",
        "Tratamentos, exames e cirurgias oftalmológicas oferecidos pela Oftalmopampa nas 11 unidades no interior do RS.",
        "../", corpo, ativo="especialidades", idioma="pt", caminho="especialidades/index.html",
        alt_caminho=None, jsonld=jsonld, alt_href_nav=None,
    )
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def gerar_equipe():
    out_dir = os.path.join(OUT, "equipe")
    os.makedirs(out_dir, exist_ok=True)

    cards = "".join(
        f'<a class="card-medico" href="{m["slug"]}.html">{avatar_bloco(m)}'
        f'<h3>{m["nome"]}</h3><p>{m["crm"]}</p></a>'
        for m in D["equipe"]
    )
    corpo_lista = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Início</a> / Equipe médica</div>
  <h1>Equipe médica Oftalmopampa</h1>
  <p>Especialistas com formação nas principais instituições do país. Clique em um médico para ver mais detalhes e agendar.</p>
</div></div>
<section><div class="wrap"><div class="equipe-lista-grade">{cards}</div></div></section>
'''
    jsonld = [breadcrumb_jsonld([("Início", ""), ("Equipe médica", "equipe/index.html")])]
    html = montar_pagina(
        "Equipe médica — Oftalmopampa", "Conheça o corpo clínico da Oftalmopampa.", "../", corpo_lista,
        ativo="equipe", idioma="pt", caminho="equipe/index.html", alt_caminho=None, jsonld=jsonld, alt_href_nav=None,
    )
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    for m in D["equipe"]:
        caminho = f'equipe/{m["slug"]}.html'
        pendencias = m.get("pendencias", [])
        pend_html = ""
        if pendencias:
            itens = "".join(f"<li>{p}</li>" for p in pendencias)
            pend_html = f'<div class="pendencias-box"><h3>⚠ Pendências a confirmar com a clínica</h3><ul>{itens}</ul></div>'

        unidades_html = (
            "".join(f'<a href="../unidades/{x}.html">{x}</a>' for x in m["unidades"])
            if m["unidades"] else campo("A confirmar")
        )

        corpo = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Início</a> / <a href="index.html">Equipe médica</a> / {m["nome"]}</div>
  <h1>{m["nome"]}</h1>
</div></div>
<section><div class="wrap">
  <div class="ficha">
    <div class="ficha-bloco ficha-medico">
      {avatar_bloco(m, grande=True)}
      <div class="ficha-linha"><b>CRM</b><span>{campo(m["crm"])}</span></div>
      <div class="ficha-linha"><b>Especialidade</b><span>{campo(m["especialidade"])}</span></div>
      <div class="ficha-linha"><b>Atende em</b><span>{unidades_html}</span></div>
    </div>
    <div class="ficha-bloco">
      <h3>Agendar consulta</h3>
      <p class="sub" style="margin-bottom:18px">Escolha a unidade mais perto de você para agendar com {m["nome"]}.</p>
      <a class="btn btn-whats" href="../unidades/index.html">Ver unidades e agendar</a>
    </div>
  </div>
  {pend_html}
</div></section>
'''
        jsonld = [
            physician_jsonld(m, caminho),
            breadcrumb_jsonld([("Início", ""), ("Equipe médica", "equipe/index.html"), (m["nome"], caminho)]),
        ]
        html = montar_pagina(
            f'{m["nome"]} — Oftalmopampa', f'{m["nome"]} — {m["crm"]}, Oftalmopampa.', "../", corpo,
            ativo="equipe", idioma="pt", caminho=caminho, alt_caminho=None, jsonld=jsonld, alt_href_nav=None,
        )
        with open(os.path.join(out_dir, f'{m["slug"]}.html'), "w", encoding="utf-8") as f:
            f.write(html)


# ============================================================
#  ES — paginas em espanhol (fronteira)
# ============================================================

def gerar_es_home():
    out_dir = os.path.join(OUT, "es")
    os.makedirs(out_dir, exist_ok=True)

    servicos_html = "".join(
        f'<a class="card" href="servicos/{s["slug"]}.html"><div class="ico">{ICONES[s["icone"]]}</div>'
        f'<h3>{s["es"]["titulo"]}</h3><p>{s["es"]["resumo"]}</p></a>' for s in D["servicos"]
    )

    unidades_fronteira = [u for u in D["unidades"] if u["fronteira"]]
    grupos = agrupar_por_cidade(unidades_fronteira)
    cards_unid = ""
    for cidade, lista in grupos:
        if len(lista) > 1:
            principal = lista[0]
            sublinks = "".join(f'<li><a href="unidades/{x["slug"]}.html">{x["rotulo"]} →</a></li>' for x in lista)
            cards_unid += (
                f'<div class="unid unid-multi" data-href="unidades/{principal["slug"]}.html">'
                f'<h3>{cidade}</h3><p>{len(lista)} unidades en la ciudad</p><ul class="sublinks">{sublinks}</ul></div>'
            )
        else:
            x = lista[0]
            cards_unid += (
                f'<a class="unid" href="unidades/{x["slug"]}.html">'
                f'<h3>{cidade}</h3><p>{x["nome"]}</p><span class="unid-link">Ver unidad →</span></a>'
            )

    corpo = f'''
<div class="hero">
  <div class="wrap hero-grade">
    <div class="hero-texto">
      <span class="selo">Oftalmología en la frontera · Rio Grande do Sul</span>
      <h1>¿Vivís en Uruguay? <em>Te atendemos en la frontera</em></h1>
      <p>Consultas, estudios y cirugías con especialistas y alta tecnología, en español y con WhatsApp internacional (+55).</p>
      <div class="acoes">
        <a class="btn btn-whats" href="unidades/index.html">Agendar por WhatsApp</a>
        <a class="btn btn-claro" href="unidades/index.html">Encontrá tu unidad</a>
      </div>
    </div>
    <div class="hero-foto">
      <img class="hero-marca-agua" src="../assets/simbolo-branco.png" alt="">
      <img class="hero-foto-img" src="../assets/pelotas02.jpg" alt="Instituto de Olhos Oftalmopampa — Pelotas">
    </div>
  </div>
</div>

<div class="numeros-flutua"><div class="wrap"><div class="numeros"><div class="linha">
  <div class="numero"><b>40+</b><span>años de trayectoria</span></div>
  <div class="numero"><b>5</b><span>ciudades en la frontera</span></div>
  <div class="numero"><b>+55</b><span>WhatsApp internacional</span></div>
  <div class="numero"><b>ES</b><span>atención en español</span></div>
</div></div></div></div>

<section id="servicos">
  <div class="wrap">
    <div class="kicker">Nuestros servicios</div>
    <h2>Todo para la salud de tus ojos, en un solo lugar</h2>
    <p class="sub">De la consulta de rutina a las cirugías, con diagnóstico por imagen y equipo especializado en cada área.</p>
    <div class="grade">{servicos_html}</div>
  </div>
</section>

<section id="unidades" class="unidades-sec">
  <div class="wrap">
    <div class="kicker">Nuestras unidades</div>
    <h2>Elegí tu unidad y escribinos por WhatsApp</h2>
    <p class="sub">Dirección, horarios y agendamiento directo — sin necesidad de llamar.</p>
    <div class="unid-grade">{cards_unid}</div>
  </div>
</section>

<section class="fronteira">
  <div class="wrap">
    <div class="kicker">Sitio en portugués</div>
    <h2>¿Preferís ver el sitio completo en portugués?</h2>
    <p>Tenemos 11 unidades en Rio Grande do Sul. La versión en portugués tiene todas las ciudades, el equipo médico completo y más detalles.</p>
    <a class="btn btn-whats" href="../index.html">Ver sitio en português →</a>
  </div>
</section>
{CARDS_CLICK_SCRIPT}
'''
    jsonld = [organizacao_jsonld("es"), breadcrumb_jsonld([("Inicio", "es/index.html")])]
    html = montar_pagina(
        "Oftalmopampa — Oftalmología en la frontera con Uruguay",
        "Oftalmología en la frontera de Rio Grande do Sul con Uruguay: consultas, estudios y cirugías en Bagé, Uruguaiana, Alegrete, Rio Grande y Dom Pedrito. Atención en español.",
        "../", corpo, ativo="home", idioma="es", caminho="es/index.html", alt_caminho="",
        jsonld=jsonld, alt_href_nav="../index.html",
    )
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def gerar_es_unidades():
    out_dir = os.path.join(OUT, "es", "unidades")
    os.makedirs(out_dir, exist_ok=True)

    unidades_fronteira = [u for u in D["unidades"] if u["fronteira"]]
    grupos = agrupar_por_cidade(unidades_fronteira)
    cards = "".join(
        card_cidade(cidade, lista, rotulo_link="Ver dirección, horario y WhatsApp →")
        for cidade, lista in grupos
    )

    corpo_lista = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Inicio</a> / Unidades</div>
  <h1>Nuestras unidades en la frontera</h1>
  <p>Elegí la ciudad más cercana para ver dirección, horario, coberturas y agendar por WhatsApp.</p>
</div></div>
<section><div class="wrap">
  <div class="lista-unidades-grade">{cards}</div>
</div></section>
'''
    jsonld = [breadcrumb_jsonld([("Inicio", "es/index.html"), ("Unidades", "es/unidades/index.html")])]
    html = montar_pagina(
        "Unidades en la frontera — Oftalmopampa",
        "Dirección, horarios y WhatsApp de las unidades Oftalmopampa en la frontera con Uruguay.",
        "../../", corpo_lista, ativo="unidades", idioma="es", caminho="es/unidades/index.html",
        alt_caminho="unidades/index.html", jsonld=jsonld, alt_href_nav="../../unidades/index.html",
    )
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    for u in unidades_fronteira:
        es = u.get("es", {})
        horario_es = es.get("horario", u["horario"])
        convenios_es = es.get("convenios", u["convenios"])
        wa = whatsapp_link(u["whatsapp"])
        tel = tel_link(u["telefone"])
        botao_wa = f'<a class="btn btn-whats" href="{wa}" target="_blank" rel="noopener">Agendar por WhatsApp</a>' if wa else \
            f'<span class="btn btn-whats" style="opacity:.55;cursor:not-allowed" title="WhatsApp a confirmar">WhatsApp a confirmar</span>'

        caminho = f'es/unidades/{u["slug"]}.html'
        corpo = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Inicio</a> / <a href="index.html">Unidades</a> / {u["cidade"]}</div>
  <h1>{u["nome"]}</h1>
  <p>{u["endereco"]}</p>
</div></div>
<section><div class="wrap">
  <div class="ficha">
    <div class="ficha-bloco">
      <h3>Información de la unidad</h3>
      <div class="ficha-linha"><b>Dirección</b><span>{campo(u["endereco"])}</span></div>
      <div class="ficha-linha"><b>Horario</b><span>{campo(horario_es)}</span></div>
      <div class="ficha-linha"><b>Teléfono</b><span><a href="{tel}">{u["telefone"]}</a></span></div>
      <div class="ficha-linha"><b>WhatsApp</b><span>{campo(u["whatsapp"])}</span></div>
      <div class="ficha-linha ficha-linha-convenios"><b>Coberturas</b>{convenios_html(convenios_es)}</div>
    </div>
    <div class="ficha-bloco">
      <h3>Agendar consulta</h3>
      <p class="sub" style="margin-bottom:18px">Hablá directo con la unidad de {u["cidade"]} por WhatsApp.</p>
      {botao_wa}
    </div>
  </div>
</div></section>
'''
        jsonld = [
            local_business_jsonld(u, caminho, "es"),
            breadcrumb_jsonld([("Inicio", "es/index.html"), ("Unidades", "es/unidades/index.html"), (u["cidade"], caminho)]),
        ]
        html = montar_pagina(
            f'{u["nome"]} — Oftalmopampa {u["cidade"]}',
            f'Oftalmología en {u["cidade"]}, frontera con Uruguay: dirección, horarios y agendamiento de la unidad {u["nome"]}.',
            "../../", corpo, ativo="unidades", idioma="es", caminho=caminho,
            alt_caminho=f'unidades/{u["slug"]}.html', jsonld=jsonld,
            alt_href_nav=f'../../unidades/{u["slug"]}.html',
        )
        with open(os.path.join(out_dir, f'{u["slug"]}.html'), "w", encoding="utf-8") as f:
            f.write(html)


def gerar_es_servicos():
    out_dir = os.path.join(OUT, "es", "servicos")
    os.makedirs(out_dir, exist_ok=True)

    cards = "".join(
        f'<a class="card" href="{s["slug"]}.html"><div class="ico">{ICONES[s["icone"]]}</div><h3>{s["es"]["titulo"]}</h3><p>{s["es"]["resumo"]}</p></a>'
        for s in D["servicos"]
    )
    corpo_lista = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Inicio</a> / Servicios</div>
  <h1>Consultas, estudios y cirugías</h1>
  <p>Todo para la salud de tus ojos, con diagnóstico por imagen y equipo especializado en cada área.</p>
</div></div>
<section><div class="wrap"><div class="grade">{cards}</div></div></section>
'''
    jsonld = [breadcrumb_jsonld([("Inicio", "es/index.html"), ("Servicios", "es/servicos/index.html")])]
    html = montar_pagina(
        "Servicios — Oftalmopampa",
        "Oftalmología general, estudios, cirugía de cataratas, refractiva, glaucoma y retina — atención en español.",
        "../../", corpo_lista, ativo="servicos", idioma="es", caminho="es/servicos/index.html",
        alt_caminho="servicos/index.html", jsonld=jsonld, alt_href_nav="../../servicos/index.html",
    )
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    for s in D["servicos"]:
        es = s["es"]
        caminho = f'es/servicos/{s["slug"]}.html'
        corpo = f'''
<div class="topo-pagina"><div class="wrap">
  <div class="breadcrumb"><a href="../index.html">Inicio</a> / <a href="index.html">Servicios</a> / {es["titulo"]}</div>
  <h1>{es["titulo"]}</h1>
</div></div>
<section><div class="wrap">
  <p class="sub" style="font-size:17px;max-width:720px">{es["texto"]}</p>
  <p class="sub" style="margin-top:28px">¿Querés agendar? <a href="../unidades/index.html" style="color:var(--azul);font-weight:700">Encontrá la unidad más cercana</a>.</p>
</div></section>
'''
        jsonld = [breadcrumb_jsonld([("Inicio", "es/index.html"), ("Servicios", "es/servicos/index.html"), (es["titulo"], caminho)])]
        html = montar_pagina(
            f'{es["titulo"]} — Oftalmopampa', es["resumo"], "../../", corpo, ativo="servicos", idioma="es",
            caminho=caminho, alt_caminho=f'servicos/{s["slug"]}.html', jsonld=jsonld,
            alt_href_nav=f'../../servicos/{s["slug"]}.html',
        )
        with open(os.path.join(out_dir, f'{s["slug"]}.html'), "w", encoding="utf-8") as f:
            f.write(html)


# ============================================================
#  SEO: sitemap.xml + robots.txt
# ============================================================

def gerar_sitemap_e_robots():
    htmls = sorted(glob.glob(os.path.join(OUT, "**", "*.html"), recursive=True))
    entradas = []
    for caminho_abs in htmls:
        rel = os.path.relpath(caminho_abs, OUT).replace(os.sep, "/")
        if rel == "index.html":
            prioridade, freq = "1.0", "weekly"
        elif rel.endswith("/index.html") and rel.count("/") == 1:
            prioridade, freq = "0.8", "weekly"
        elif rel == "es/index.html":
            prioridade, freq = "0.9", "weekly"
        else:
            prioridade, freq = "0.6", "monthly"
        entradas.append((DOMINIO + rel, prioridade, freq))

    urlset = "\n".join(
        f'  <url><loc>{loc}</loc><lastmod>{HOJE}</lastmod><changefreq>{freq}</changefreq><priority>{pri}</priority></url>'
        for loc, pri, freq in entradas
    )
    sitemap = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urlset}\n</urlset>\n'
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap)

    robots = f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}sitemap.xml\n"
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)

    return len(entradas)


if __name__ == "__main__":
    gerar_home()
    gerar_unidades()
    gerar_servicos()
    gerar_equipe()
    gerar_especialidades()
    gerar_es_home()
    gerar_es_unidades()
    gerar_es_servicos()
    total = gerar_sitemap_e_robots()
    print(f"Build concluido: PT (home + 11 unidades + 6 servicos + 6 medicos) + ES (home + 7 unidades + 6 servicos). "
          f"sitemap.xml com {total} URLs.")
