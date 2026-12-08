"""Gera as versões para WordPress das páginas (bloco HTML personalizado).

Uso: python3 wordpress/build.py
Saída: wordpress/linktree.html e wordpress/cardapio-10x.html
Cada arquivo é o conteúdo de UM bloco "HTML personalizado" da página no WordPress,
usado com o modelo "Rampy em branco" (sem cabeçalho e rodapé do tema).
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "wordpress"

PIXEL_ID = "837529198132415"  # mesmo pixel da lp.rampylab.com

PIXEL = f"""<!-- Meta Pixel -->
<script>
!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;
n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window, document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '{PIXEL_ID}');
fbq('track', 'PageView');
</script>
<noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id={PIXEL_ID}&ev=PageView&noscript=1"></noscript>
<!-- /Meta Pixel -->"""

# Neutraliza o espaçamento e as larguras do tema para a página ocupar a tela toda.
WP_RESET = """<style>
  html,body{margin:0!important;padding:0!important}
  .wp-site-blocks,.wp-site-blocks>*,.wp-block-post-content,.entry-content{
    max-width:none!important;margin:0!important;padding:0!important}
  .wp-block-post-content>*,.wp-site-blocks>*+*{margin-block-start:0!important;max-width:none!important}
  .wp-block-html{margin:0!important}
</style>"""


def fragment(src: str, *, fonts: str, extra=lambda s: s) -> str:
    html = (ROOT / src).read_text(encoding="utf-8")
    styles = "\n".join(re.findall(r"<style>.*?</style>", html.split("</head>")[0], re.S))
    body = re.search(r"<body[^>]*>(.*)</body>", html, re.S).group(1).strip()
    body = extra(body)
    return "\n".join([fonts, WP_RESET, styles, PIXEL, body])


FONT_LINKS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={fam}&display=swap" rel="stylesheet">"""


def links_extra(body: str) -> str:
    # Botão "Bastidores" fica escondido até ter link.
    body = re.sub(r'\s*<li class="rv">\s*<a class="link" data-link="bastidores".*?</li>', "", body, flags=re.S)
    body = body.replace(
        'cardapio10x: "https://willbusinessads-jpg.github.io/rampy-food-paginas/cardapio-10x/"',
        'cardapio10x: "https://rampyfood.com/cardapio-10x/"',
    )
    assert "rampyfood.com/cardapio-10x" in body
    return body


def cardapio_extra(body: str) -> str:
    return '<div id="top"></div>\n' + body


(OUT / "linktree.html").write_text(
    fragment("rampy-links/index.html",
             fonts=FONT_LINKS.format(fam="Montserrat:wght@400;600;800"),
             extra=links_extra),
    encoding="utf-8")
(OUT / "cardapio-10x.html").write_text(
    fragment("cardapio-10x/index.html",
             fonts=FONT_LINKS.format(fam="Montserrat:ital,wght@0,400;0,600;0,800;1,400"),
             extra=cardapio_extra),
    encoding="utf-8")
print("ok")
