# Due Voci – pulsante "Ascolta" con la sintesi vocale del browser (Web Speech).
import json

import streamlit.components.v1 as components


def pulsante_ascolta(testo, lingua="ro-RO", n=0, etichetta="🔊", rate=0.9):
    """Legge `testo` ad alta voce nel browser. `n` rende unico l'id del pulsante; `rate` più basso = più lento."""
    testo_js = json.dumps(testo)
    components.html(
        f"""
        <button id="b{n}" aria-label="Ascolta / Ascultă"
          style="font-family:system-ui,-apple-system,sans-serif;font-size:17px;font-weight:600;padding:8px 18px;
                 border:1.5px solid #3D4F63;border-radius:999px;background:#fff;color:#1F2328;cursor:pointer">
          {etichetta}
        </button>
        <script>
          document.getElementById("b{n}").onclick = function () {{
            var u = new SpeechSynthesisUtterance({testo_js});
            u.lang = "{lingua}";
            u.rate = {rate};
            var v = window.speechSynthesis.getVoices().find(function (x) {{ return x.lang.replace("_", "-") === "{lingua}"; }});
            if (v) {{ u.voice = v; }}
            window.speechSynthesis.cancel();
            window.speechSynthesis.speak(u);
          }};
        </script>
        """,
        height=55,
    )
