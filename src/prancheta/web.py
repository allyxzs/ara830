"""Página: prancheta de ilustrador inclinada, papel vegetal sobre a revista."""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 830 · Ilustração Editorial — prancheta</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;font-family:Georgia,'Times New Roman',serif;color:#2b2118;
    background:
      repeating-linear-gradient(93deg,#7a5a3a 0 118px,#6e5133 118px 122px),
      #755636;min-height:100vh;padding:34px 18px 60px}
  .prancheta{position:relative;max-width:1180px;margin:0 auto;
    transform:rotate(-1.1deg);background:#c9a877;
    border:3px solid #8a6a42;border-radius:8px;
    box-shadow:0 26px 44px rgba(20,12,4,.55),inset 0 0 0 8px #bd9a66;
    padding:52px 58px 44px 64px}
  .regua-topo,.regua-lado{position:absolute;background:#e7d6ae;
    border:1px solid #a98d5c;color:#6b5636;font-size:10px;
    font-family:'Courier New',monospace}
  .regua-topo{top:12px;left:64px;right:58px;height:26px;
    background-image:repeating-linear-gradient(90deg,#8a6f45 0 1px,transparent 1px 10px),
      repeating-linear-gradient(90deg,#8a6f45 0 2px,transparent 2px 50px);
    background-size:100% 9px,100% 16px;background-repeat:no-repeat;
    display:flex;justify-content:space-between;padding:12px 4px 0}
  .regua-lado{left:14px;top:52px;bottom:44px;width:28px;
    background-image:repeating-linear-gradient(0deg,#8a6f45 0 1px,transparent 1px 10px),
      repeating-linear-gradient(0deg,#8a6f45 0 2px,transparent 2px 50px);
    background-size:9px 100%,16px 100%;background-repeat:no-repeat;
    writing-mode:vertical-rl;padding:4px 0 4px 15px;letter-spacing:38px}
  .presilha{position:absolute;top:-14px;left:50%;transform:translateX(-50%);
    width:190px;height:34px;background:#9aa0a3;border:2px solid #6f7477;
    border-radius:6px;box-shadow:0 4px 8px rgba(0,0,0,.35)}
  .presilha::after{content:"";position:absolute;left:50%;top:6px;
    transform:translateX(-50%);width:70px;height:12px;border-radius:8px;
    background:#7d8387;border:1px solid #5d6265}
  .folha{display:grid;grid-template-columns:1fr 300px;gap:30px}
  .revista{position:relative;background:#f7f1df;padding:30px 34px 26px;
    box-shadow:0 6px 16px rgba(60,40,15,.35)}
  .fita{position:absolute;width:104px;height:28px;background:rgba(232,214,150,.78);
    border-left:1px dashed rgba(150,125,70,.6);
    border-right:1px dashed rgba(150,125,70,.6);z-index:5}
  .fita.a{top:-12px;left:-30px;transform:rotate(-38deg)}
  .fita.b{top:-12px;right:-30px;transform:rotate(38deg)}
  .fita.c{bottom:-12px;left:-30px;transform:rotate(38deg)}
  .fita.d{bottom:-12px;right:-30px;transform:rotate(-38deg)}
  .cabecalho{border-bottom:3px double #2b2118;padding-bottom:8px;margin-bottom:14px;
    display:flex;justify-content:space-between;align-items:baseline}
  .cabecalho h1{font-size:30px;margin:0;letter-spacing:.5px}
  .cabecalho span{font-style:italic;font-size:14px;color:#6b5636}
  .colunas{column-count:2;column-gap:26px;column-rule:1px solid #d8c9a3;
    font-size:14.5px;line-height:1.55;text-align:justify;color:#453723}
  .colunas p{margin:0 0 10px}
  .colunas p:first-child::first-letter{font-size:40px;float:left;
    line-height:.9;padding:2px 6px 0 0;color:#8c4a2f}
  .vegetal{position:relative;margin-top:18px;background:rgba(252,250,240,.82);
    border:1px solid rgba(160,145,110,.65);
    box-shadow:0 3px 10px rgba(80,60,30,.25);padding:14px}
  .vegetal::before{content:"papel vegetal — prova da ilustração";
    position:absolute;top:-11px;left:16px;background:#f7f1df;padding:0 8px;
    font-style:italic;font-size:12.5px;color:#7a6544}
  .vegetal svg{width:100%;height:auto;display:block}
  .legenda{font-size:13.5px;font-style:italic;color:#5c4a30;margin:12px 2px 0;
    border-top:1px solid #d8c9a3;padding-top:8px}
  .miniaturas{display:flex;gap:12px;margin-top:14px}
  .miniaturas button{flex:1;background:rgba(252,250,240,.9);cursor:pointer;
    border:1px solid #b6a37c;padding:6px;font-family:inherit;
    font-size:11.5px;font-style:italic;color:#5c4a30}
  .miniaturas button.ativa{outline:2px solid #8c4a2f}
  .miniaturas svg{width:100%;height:auto;display:block;pointer-events:none}
  .margem{font-family:'Segoe Print','Bradley Hand',cursive;color:#3d4a6b}
  .margem h2{font-size:19px;margin:4px 0 6px;transform:rotate(-1.4deg)}
  .margem label{display:block;font-size:14px;margin:16px 0 4px;
    transform:rotate(-.6deg)}
  .margem input[type=text],.margem textarea,.margem select{width:100%;
    font-family:Georgia,serif;font-size:14.5px;color:#2b2118;
    background:rgba(247,241,223,.92);border:none;
    border-bottom:2px solid #8a7a5c;padding:7px 8px;outline:none}
  .margem textarea{min-height:118px;resize:vertical;line-height:1.45}
  .potes{display:flex;gap:14px;margin-top:8px}
  .pote{background:none;border:none;cursor:pointer;text-align:center;
    font-family:inherit;font-size:12px;color:#3d4a6b;padding:0}
  .pote .vidro{display:block;width:52px;height:46px;margin:0 auto 4px;
    border-radius:6px 6px 10px 10px;border:2px solid rgba(40,30,20,.55);
    box-shadow:inset 0 -12px 0 rgba(0,0,0,.28),0 3px 5px rgba(60,40,15,.4);
    position:relative}
  .pote .vidro::before{content:"";position:absolute;top:-9px;left:8px;right:8px;
    height:9px;background:#2b2118;border-radius:3px 3px 0 0}
  .pote.ativo .vidro{outline:3px solid #b35c33;outline-offset:2px}
  .ilustrar{margin-top:24px;width:100%;cursor:pointer;font-family:inherit;
    font-size:18px;color:#f7f1df;background:#8c4a2f;border:2px solid #6e3822;
    border-radius:4px;padding:12px;transform:rotate(-.8deg);
    box-shadow:0 4px 0 #5c2e1b}
  .ilustrar:active{transform:translateY(3px) rotate(-.8deg);box-shadow:none}
  .nota{font-size:13px;line-height:1.5;margin-top:18px;transform:rotate(-1deg)}
  .ficha{margin-top:16px;font-size:13.5px;line-height:1.65;color:#453723;
    background:rgba(247,241,223,.85);border:1px dashed #a98d5c;padding:10px 14px}
  .erro{color:#9c2b1e;font-weight:bold}
  @media(max-width:900px){.folha{grid-template-columns:1fr}
    .prancheta{padding:52px 22px 36px 52px}.colunas{column-count:1}}
</style>
</head>
<body>
<main class="prancheta">
  <div class="presilha" aria-hidden="true"></div>
  <div class="regua-topo" aria-hidden="true"><span>0</span><span>5</span><span>10</span><span>15</span><span>20</span><span>25</span><span>30</span></div>
  <div class="regua-lado" aria-hidden="true">0 5 10 15 20 25</div>
  <div class="folha">
    <section class="revista">
      <span class="fita a"></span><span class="fita b"></span>
      <span class="fita c"></span><span class="fita d"></span>
      <div class="cabecalho">
        <h1>Ilustração Editorial</h1><span>ARA 830 · prova nº 1</span>
      </div>
      <div class="colunas" id="colunas">
        <p>Antes do sol nascer, o pescador empurrava o barco pela areia e
        olhava o mar. As ondas batiam no porto, a gaivota riscava o horizonte
        e a vela branca recolhia o vento da manhã.</p>
        <p>O farol apagava devagar, a maré subia na praia e o barco voltava
        com a rede cheia. Quem mora perto do mar aprende o relógio das
        ondas: cada onda conta uma história do oceano.</p>
      </div>
      <div class="vegetal">
        <div id="palco" aria-live="polite"></div>
        <p class="legenda" id="legenda">A prova aparece aqui, sob o papel
        vegetal. Troque o pote de tinta e ilustre de novo.</p>
        <div class="miniaturas" id="miniaturas"></div>
      </div>
    </section>
    <aside class="margem">
      <h2>anotações do ilustrador ✎</h2>
      <label for="titulo">título da matéria</label>
      <input type="text" id="titulo" value="O farol que acordava a vila">
      <label for="texto">texto (cole a matéria aqui)</label>
      <textarea id="texto">Antes do sol nascer, o pescador empurrava o barco pela areia e olhava o mar. As ondas batiam no porto, a gaivota riscava o horizonte e a vela branca recolhia o vento da manhã. O farol apagava devagar, a maré subia na praia e o barco voltava com rede cheia de peixe e sal na camisa. Quem mora perto do mar aprende o relógio das ondas: cada onda conta uma história do oceano, cada barco guarda o cheiro da costa.</textarea>
      <label>estilo — clique num pote</label>
      <div class="potes" id="potes">
        <button class="pote ativo" data-estilo="nanquim" type="button">
          <span class="vidro" style="background:#1c1c22"></span>nanquim</button>
        <button class="pote" data-estilo="colagem" type="button">
          <span class="vidro" style="background:#b35c33"></span>colagem</button>
        <button class="pote" data-estilo="aquarela" type="button">
          <span class="vidro" style="background:#7fa8b8"></span>aquarela</button>
        <button class="pote" data-estilo="xilogravura" type="button">
          <span class="vidro" style="background:#4a3220"></span>xilo</button>
      </div>
      <label for="formato">formato da página</label>
      <select id="formato">
        <option value="revista">revista (retrato 600×800)</option>
        <option value="site">site (paisagem 960×540)</option>
        <option value="quadrado">quadrado (720×720)</option>
      </select>
      <button class="ilustrar" id="ilustrar" type="button">ilustrar a matéria</button>
      <p class="nota">a mesma matéria gera sempre a mesma prova —
      a semente nasce do texto. nada sai desta máquina.</p>
      <div class="ficha" id="ficha">ficha da prova: aguardando a primeira ilustração.</div>
    </aside>
  </div>
</main>
<script>
let estilo = "nanquim";
let variantes = [];
const $ = id => document.getElementById(id);
document.querySelectorAll(".pote").forEach(p => p.addEventListener("click", () => {
  document.querySelectorAll(".pote").forEach(q => q.classList.remove("ativo"));
  p.classList.add("ativo"); estilo = p.dataset.estilo; ilustrar();
}));
function mostrar(i, alt) {
  $("palco").innerHTML = variantes[i].svg;
  $("legenda").textContent = alt;
  document.querySelectorAll("#miniaturas button").forEach((b, j) =>
    b.classList.toggle("ativa", j === i));
}
async function ilustrar() {
  const corpo = {titulo: $("titulo").value, texto: $("texto").value,
                 estilo, formato: $("formato").value};
  try {
    const r = await fetch("/api/ilustrar", {method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(corpo)});
    const d = await r.json();
    if (!r.ok) throw new Error(d.erro || "erro desconhecido");
    variantes = d.variantes;
    $("miniaturas").innerHTML = "";
    variantes.forEach((v, i) => {
      const b = document.createElement("button");
      b.type = "button"; b.innerHTML = v.svg + v.nome.split("—")[0];
      b.addEventListener("click", () => mostrar(i, d.alt_text));
      $("miniaturas").appendChild(b);
    });
    mostrar(0, d.alt_text);
    const chaves = d.palavras_chave.map(c => c.palavra + " (" + c.ocorrencias + ")").join(", ");
    const paleta = d.paleta.map(c => c.nome + " " + c.hex).join(" · ");
    $("ficha").textContent = "tema: " + d.tema + " · palavras-chave: " + chaves +
      " · paleta: " + paleta + " · contraste tinta/fundo " +
      d.contraste_tinta_fundo + ":1";
    const paragrafos = $("texto").value.split(/\n+/).filter(Boolean);
    $("colunas").innerHTML = paragrafos.map(p => {
      const div = document.createElement("div"); div.textContent = p;
      return "<p>" + div.innerHTML + "</p>"; }).join("");
  } catch (e) {
    $("legenda").innerHTML = '<span class="erro">Não deu: ' + e.message + "</span>";
  }
}
$("ilustrar").addEventListener("click", ilustrar);
$("formato").addEventListener("change", ilustrar);
ilustrar();
</script>
</body>
</html>
"""
