#!/usr/bin/env python3
"""Abre a documentação e todos os exemplos nos dois temas e em duas larguras e confere o que dá para medir:
rolagem horizontal, erros de console, imagens quebradas, tema aplicado e fontes do sistema carregadas.
Nas páginas com menu lateral, recolhe o menu numa janela baixa e confere que nenhum item some e que dá para expandir de novo.
As telas novas da 1.1.0 (TOUCH_PAGES) passam também por 360, 390 e 768 px com toque: alvos de 40 px (48 px no botão
principal), campos de 16 px, nada cortado, tabela em cartões, conversa em tela inteira com o campo no rodapé, barra de
ação ao alcance do polegar, central de avisos como folha que sobe de baixo e áreas seguras no CSS.

    python3 tests/pages.py [--shots pasta] [nome ...]      # nomes: docs, galeria, painel, fila etc.; sem nomes, confere tudo
"""
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SIZES = [(1440, 900), (390, 844)]
TOUCH_PAGES = {"etapas", "conversas", "tabela", "painel"}
TOUCH_SIZES = [(360, 740), (390, 844), (768, 1024)]


def key(path: Path) -> str:
    """Nome de uma página nos argumentos e nas capturas: docs para a documentação, galeria para a lista de exemplos."""
    if path.parent.name == "docs":
        return "docs"
    return "galeria" if path.stem == "index" else path.stem


def targets(names: list) -> list:
    pages = [ROOT / "docs" / "index.html"] + sorted((ROOT / "docs" / "examples").glob("*.html"))
    return [p for p in pages if not names or key(p) in names]


COLLAPSED = """() => {
    const items = [...document.querySelectorAll('.he-sidebar .he-side__item')];
    const seen = (n) => { if (!n) return false; const r = n.getBoundingClientRect(); return r.width > 4 && r.height > 4; };
    const toggle = document.querySelector('.he-sidebar [data-he-sidebar-toggle]');
    const r = toggle.getBoundingClientRect();
    const side = document.querySelector('.he-side');
    return {
        collapsed: document.documentElement.classList.contains('he-nav-collapsed'),
        blank: items.filter((i) => !seen(i.querySelector('.he-side__icon')) && !seen(i.querySelector('.he-side__text'))).length,
        unnamed: items.filter((i) => !i.getAttribute('data-he-tip')).length,
        inside: r.top >= 0 && r.bottom <= innerHeight,
        reachable: toggle.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)),
        sideways: side.scrollWidth - side.clientWidth
    };
}"""


def collapsed_menu(page) -> list:
    """Menu lateral recolhido em uma janela baixa: todo item mostra ícone ou inicial e tem nome na dica, o botão do
    rodapé cabe na janela e o menu volta a abrir. Devolve a lista de achados."""
    toggle = ".he-sidebar [data-he-sidebar-toggle]"
    if not page.locator(toggle).count():
        return []
    page.set_viewport_size({"width": 1440, "height": 560})
    page.click(toggle)
    page.wait_for_timeout(300)
    info = page.evaluate(COLLAPSED)
    bad = []
    if not info["collapsed"]:
        bad.append("o menu não recolheu")
    if info["blank"]:
        bad.append(f"{info['blank']} item(ns) em branco no menu recolhido")
    if info["unnamed"]:
        bad.append(f"{info['unnamed']} item(ns) do menu sem data-he-tip")
    if not info["inside"] or not info["reachable"]:
        bad.append("botão de expandir fora da janela com o menu recolhido")
    if info["sideways"] > 0:
        bad.append("o menu recolhido rola de lado")
    if not bad:
        page.click(toggle)
        if page.evaluate("() => document.documentElement.classList.contains('he-nav-collapsed')"):
            bad.append("o menu não expandiu de volta")
    return bad


TOUCH = """() => {
    const vw = innerWidth, out = { small: [], primary: [], fonts: [], cut: [] };
    const seen = (n) => { if (n.closest('[hidden], .he-sr, [aria-hidden="true"]')) return false; const r = n.getBoundingClientRect(), c = getComputedStyle(n); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none'; };
    const textLink = (n) => n.matches('.he-card__link, .he-job__title a, .he-drawer__grip') || (n.tagName === 'A' && !!n.closest('p, .he-small, .he-help, .he-crumbs, .he-sidebar__note, .he-empty__text, .he-list__sub'));
    const sr = (n) => { for (let p = n; p; p = p.parentElement) { const r = p.getBoundingClientRect(); if (r.width <= 1 && r.height <= 1) return true; } return false; };
    const label = (n) => (n.id ? '#' + n.id : n.tagName.toLowerCase() + '.' + String(n.className).split(' ')[0]) + ' ' + (n.getAttribute('aria-label') || n.textContent || '').trim().slice(0, 30);
    const hit = (n) => {   /* área de toque: a caixa ou um ::before ou ::after posicionado que a amplia */
        const r = n.getBoundingClientRect(); let w = r.width, h = r.height;
        ['::before', '::after'].forEach((pe) => { const c = getComputedStyle(n, pe); if (c.content === 'none' || c.position !== 'absolute') return; w = Math.max(w, parseFloat(c.width) || 0); h = Math.max(h, parseFloat(c.height) || 0); });
        return [w, h];
    };
    document.querySelectorAll('a[href], button, input:not([type=hidden]), select, textarea, [role=switch], summary').forEach((n) => {
        if (!seen(n) || textLink(n) || sr(n) || (n.closest('.he-sidebar') && !document.documentElement.classList.contains('he-nav-open'))) return;
        if (n.matches('input[type=checkbox], input[type=radio]')) return;
        const [w, h] = hit(n), r = n.getBoundingClientRect();
        if (!(n.matches('textarea')) && Math.min(w, h) < 39.5) out.small.push(label(n) + ' ' + Math.round(w) + 'x' + Math.round(h));
        if (n.matches('.he-btn--primary') && r.height < 47.5) out.primary.push(label(n) + ' ' + Math.round(r.height));
        if (n.matches('input, textarea, select') && parseFloat(getComputedStyle(n).fontSize) < 16) out.fonts.push(label(n));
    });
    const clipped = (n) => { for (let p = n.parentElement; p && p !== document.body; p = p.parentElement) if (getComputedStyle(p).overflowX !== 'visible') return true; return false; };
    document.querySelectorAll('.he-main *, .he-topbar *, .he-layers *').forEach((n) => {
        if (!seen(n) || sr(n)) return;
        const r = n.getBoundingClientRect();
        if ((r.right > vw + 1 || r.left < -1) && !clipped(n) && getComputedStyle(n).position !== 'fixed') out.cut.push(label(n) + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
    });
    out.cut = out.cut.slice(0, 6);
    return out;
}"""

SAFE_WANT = [".he-actionbar", ".he-inbox__foot", ".he-offline", ".he-drawer__body:last-child", ".he-mnav", ".he-drawer__foot"]


def safe_area_missing() -> list:
    """Seletores de rodapé e faixa fixa que precisam somar env(safe-area-inset-*) no CSS publicado."""
    css = (ROOT / "dist" / "hedesign.css").read_text()
    rules = re.findall(r"([^{}]+)\{([^{}]*)\}", css)
    return [w for w in SAFE_WANT if not any(w in sel and "safe-area-inset" in body for sel, body in rules)]


def touch_checks(page, name: str, width: int) -> list:
    """Celular e tablet de verdade: alvos, campos, cortes e o que cada tela nova promete no toque."""
    bad = []
    info = page.evaluate(TOUCH)
    if info["small"]:
        bad.append("alvo menor que 40 px: " + ", ".join(info["small"][:4]))
    if info["primary"]:
        bad.append("botão principal menor que 48 px: " + ", ".join(info["primary"][:3]))
    if info["fonts"]:
        bad.append("campo com menos de 16 px: " + ", ".join(info["fonts"][:3]))
    if info["cut"]:
        bad.append("cortado na lateral: " + ", ".join(info["cut"][:3]))
    phone = width <= 760
    if name == "tabela":
        cards = page.evaluate("() => [getComputedStyle(document.querySelector('#ex-itens tbody tr')).display, Math.round(document.querySelector('#ex-itens thead').getBoundingClientRect().height)]")
        if phone and (cards[0] != "block" or cards[1] > 1):
            bad.append(f"tabela não virou cartões: {cards}")
        page.click("[data-he-columns]")
        page.wait_for_timeout(450)
        box = ".he-layers .he-drawer" if phone else ".he-colpick"
        if not page.locator(box + " input[data-col]").count():
            bad.append("seletor de colunas não abriu")
        bad += [f"seletor de colunas: {b}" for b in page.evaluate(TOUCH)["small"][:2]]
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)
    if name == "conversas":
        panes = "() => Array.from(document.querySelectorAll('#ex-inbox > .he-inbox__pane')).map((p) => p.getClientRects().length > 0)"
        if phone:
            if page.evaluate(panes) != [True, False, False]:
                bad.append("no celular a lista não vem sozinha")
            page.click(".he-convo >> nth=1")
            page.wait_for_timeout(250)
            if page.evaluate(panes) != [False, True, False]:
                bad.append("a conversa não abriu em tela inteira")
            page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(150)
            foot = page.evaluate("() => (function (r) { return [Math.round(r.bottom), innerHeight, Math.round(r.width)]; })(document.querySelector('#ex-inbox .he-inbox__thread .he-inbox__foot').getBoundingClientRect())")
            if abs(foot[0] - foot[1]) > 1 or foot[2] < width - 1:
                bad.append(f"campo da conversa fora do rodapé: {foot}")
            bad += [f"conversa aberta: {b}" for b in page.evaluate(TOUCH)["small"][:2]]
            page.click("#ex-inbox .he-inbox__thread .he-inbox__back")
            page.wait_for_timeout(150)
            if page.evaluate(panes) != [True, False, False]:
                bad.append("Voltar não devolve a lista")
        elif page.evaluate(panes)[:2] != [True, True]:
            bad.append("no tablet a lista e a conversa não aparecem juntas")
    if name == "etapas":
        bar = page.evaluate("() => (function (r) { return [Math.round(r.bottom), innerHeight]; })(document.querySelector('.he-actionbar').getBoundingClientRect())")
        if phone and abs(bar[0] - bar[1]) > 1:
            bad.append(f"botão principal longe do polegar: {bar}")
        cols = page.evaluate("() => new Set(Array.from(document.querySelectorAll('.ex-step:not([hidden]) .he-field')).map((f) => Math.round(f.getBoundingClientRect().left))).size")
        if cols != 1:
            bad.append("formulário em mais de uma coluna")
    if page.locator(".he-topbar [data-he-notices]").count():
        page.click(".he-topbar [data-he-notices]")
        page.wait_for_timeout(500)
        sheet = page.evaluate("() => { const d = document.querySelector('.he-layers .he-drawer'); if (!d) return null; const r = d.getBoundingClientRect(); return [Math.round(r.bottom), innerHeight, Math.round(r.left), Math.round(r.right), innerWidth]; }")
        if sheet is None:
            bad.append("a central de avisos não abriu")
        elif phone and (abs(sheet[0] - sheet[1]) > 1 or sheet[2] != 0 or abs(sheet[3] - sheet[4]) > 1):
            bad.append(f"central de avisos não é folha que sobe de baixo: {sheet}")
        else:
            bad += [f"central de avisos: {b}" for b in page.evaluate(TOUCH)["small"][:2]]
        page.keyboard.press("Escape")
        page.wait_for_timeout(250)
    return bad


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    shots = None
    if "--shots" in sys.argv:
        shots = Path(sys.argv[sys.argv.index("--shots") + 1])
        args = [a for a in args if a != str(shots)]
        shots.mkdir(parents=True, exist_ok=True)
    failures, count = [], 0
    missing = safe_area_missing()
    if missing:
        failures.append("FALHA hedesign.css: sem env(safe-area-inset-*) em " + ", ".join(missing))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--no-sandbox"])
        for path in targets(args):
            for theme in ("light", "dark"):
                sizes = SIZES + ([s for s in TOUCH_SIZES if s not in SIZES] if key(path) in TOUCH_PAGES else [])
                for width, height in sizes:
                    touch = key(path) in TOUCH_PAGES and width <= 768
                    context = browser.new_context(viewport={"width": width, "height": height}, color_scheme=theme, has_touch=touch)
                    context.add_init_script(f'try {{ localStorage.setItem("he.theme", "{theme}"); }} catch (e) {{}}')
                    page = context.new_page()
                    errors = []
                    page.on("console", lambda m, errors=errors: errors.append(m.text[:160]) if m.type == "error" else None)
                    page.on("pageerror", lambda e, errors=errors: errors.append(str(e)[:160]))
                    page.goto(path.as_uri(), wait_until="load")
                    page.wait_for_timeout(350)
                    info = page.evaluate("""() => ({
                        theme: document.documentElement.getAttribute('data-he-theme'),
                        overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                        broken: [...document.images].filter((i) => i.complete && !i.naturalWidth && !i.loading).map((i) => i.getAttribute('src')),
                        he: typeof window.HE === 'object',
                        sprite: !!document.getElementById('he-sprite'),
                        bg: getComputedStyle(document.body).backgroundColor
                    })""")
                    label = f"{path.relative_to(ROOT / 'docs')} {width} {theme}"
                    bad = []
                    if info["theme"] != theme:
                        bad.append(f"tema {info['theme']}")
                    if info["overflow"] > 1:
                        bad.append(f"rolagem horizontal de {info['overflow']}px")
                    if errors:
                        bad.append("console: " + " | ".join(errors[:3]))
                    if info["broken"]:
                        bad.append("imagem quebrada: " + ", ".join(info["broken"][:3]))
                    if not info["he"] or not info["sprite"]:
                        bad.append("window.HE ou o sprite não carregou")
                    expected = "rgb(244, 242, 238)" if theme == "light" else "rgb(19, 19, 22)"
                    if info["bg"] != expected and "pagina" not in path.stem:
                        bad.append(f"fundo {info['bg']}")
                    if shots:
                        page.screenshot(path=str(shots / f"{key(path)}-{width}-{theme}.png"))
                    if width >= 1024 and theme == "light":
                        bad += collapsed_menu(page)
                    if touch:
                        bad += touch_checks(page, key(path), width)
                    count += 1
                    if bad:
                        failures.append(f"FALHA {label}: " + "; ".join(bad))
                    context.close()
        browser.close()
    print("\n".join(failures) if failures else "sem achados.")
    print(f"{count} combinações conferidas, {len(failures)} com falha.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
