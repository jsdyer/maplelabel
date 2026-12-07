"""Small illustrated links to real pairs. Shapes stand for categories, never certification."""
from html import escape
from urllib.parse import urlencode

# Original package symbols. The illustrations carry no label or origin claims.
SCENES = {
    "coffee": ("#f6cf97", """
      <path fill="#206354" d="M14 10h39l-3 9 4 46H10l6-46z"/>
      <path d="M16 18h34M12 60h40"/>
      <rect x="19" y="26" width="25" height="25" rx="12" fill="#fff0bc"/>
      <ellipse cx="31" cy="38" rx="5" ry="9" transform="rotate(32 31 38)" fill="#9a5535"/>
      <path d="M36 31q-7 3-4 8t-6 6" fill="none"/>
      <g transform="rotate(-16 63 46)"><path d="M51 19h25v50H51z" fill="#cf4a32"/>
      <path d="M51 25h25M51 63h25"/><path d="m51 45 25-13v13L51 58z" fill="#ffdf79"/></g>"""),
    "wheat": ("#dce8b6", """
      <path d="M11 19h33l9 6v40H20l-9-6z" fill="#cf4a32"/>
      <path d="M11 19l9 6h33m-33 0v40" fill="none"/>
      <path fill="#f6d277" d="M23 45q12 3 25 0-2 12-13 12t-12-12z"/>
      <path d="M29 37h5v5h-5zm9-4h5v5h-5z" fill="#ffe4a2"/>
      <rect x="51" y="7" width="22" height="58" rx="2" fill="#3b6175"/>
      <path fill="#ffe5a5" d="M56 27h12v30H56z"/><path d="M60 27v30m4-30v30M55 16h14" stroke-width="1.4"/>"""),
    "ketchup": ("#f5b6a2", """
      <path d="M13 64V32q0-6 9-10V9h13v13q9 4 9 10v32z" fill="#b9362b"/>
      <path d="M21 7h15v9H21zM14 34h29v18H14z" fill="#fff4cd"/>
      <path d="M28 38l4 5-4 5-4-5z" fill="#236252"/>
      <path d="M48 64V33q0-4 5-6V17h13v10q5 2 5 6v31z" fill="#dd5230"/>
      <path d="M52 12h15v8H52z" fill="#266752"/>
      <path d="M49 36h21v16H49z" fill="#ffd76c"/>
      <circle cx="62" cy="57" r="10" fill="#ed6842"/><path d="m55 49 7 2 6-3-2 6-4-2-4 3 1-4z" fill="#2a7049"/>"""),
    "paper": ("#bddfdd", """
      <path fill="#fff8da" d="M34 18q20-12 40 0v40q-20 12-40 0z"/>
      <ellipse cx="54" cy="18" rx="20" ry="8" fill="#fff"/>
      <ellipse cx="54" cy="18" rx="6" ry="3" fill="#9c7956"/>
      <path d="M63 26v35" stroke-dasharray="2 4"/>
      <path fill="#f5b6a2" d="M38 32h17v16H38z"/>
      <path d="M10 39q17-10 34 0v23q-17 9-34 0z" fill="#fff8da"/>
      <ellipse cx="27" cy="39" rx="17" ry="7" fill="#fff"/>
      <ellipse cx="27" cy="39" rx="6" ry="3" fill="#9c7956"/>
      <path d="M12 42v17l11 9V46z" fill="#fff"/>"""),
}

PAIRS = (
    ("coffee", "Coffee and chocolate", "Who names the factory street?", "kick-ass-coffee", "coffee-crisp"),
    ("wheat", "Cereal and pasta", "Which maker names Canadian wheat?", "original-shreddies", "catelli-multigrain"),
    ("ketchup", "Two ketchups", "Where did the tomatoes grow?", "frenchs-ketchup", "canada-sauce-ketchup"),
    ("paper", "Paper products", "Do they share a maker?", "cashmere", "spongetowels"),
)


def shelf(products):
    links = []
    for scene, label, question, left, right in PAIRS:
        if left not in products or right not in products or left == right:
            raise ValueError("Invalid shelf pair " + scene)
        colour, art = SCENES[scene]
        href = escape("./?" + urlencode(dict(product=left, compare=right)) + "#comparison")
        links.append(f"""<a href="{href}">
          <svg viewBox="0 0 84 76" aria-hidden="true" style="background:{colour}">
          <ellipse cx="42" cy="65" rx="35" ry="4" fill="#172d28" opacity=".18"/>
          <g stroke="#2c221f" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{art}</g></svg>
          <span><strong>{escape(label)}</strong>{escape(question)}</span></a>""")
    return '<div class="shelf" role="group" aria-label="Compare a pair of products">' + ''.join(links) + '</div>'
