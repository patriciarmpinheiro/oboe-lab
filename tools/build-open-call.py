"""Builds forms/index.html (the open call) with six identical piece blocks.
Field names are kept exactly as before, so Netlify Forms and earlier
submissions line up column for column."""
import sys, html
OUT = sys.argv[1]
KEY = ('M31.27 96.36 A50 50 0 1 1 68.73 96.36 C61.31 99.36 62.48 104.05 69.42 111.24 '
       'A27 27 0 1 1 30.58 111.24 C37.52 104.05 38.69 99.36 31.27 96.36 Z '
       'M35 50 a15 15 0 1 0 30 0 a15 15 0 1 0 -30 0 Z')

def logo(colors, size, tag='a', href='/'):
    h = f' href="{href}"' if tag == 'a' else ''
    return (f'<{tag} class="op-logo" style="{colors};font-size:{size}" aria-label="The Oboe Playground"{h}>'
            '<span class="op-the" aria-hidden="true">THE</span>'
            f'<svg viewBox="0 0 100 157" aria-hidden="true" focusable="false"><path fill="currentColor" fill-rule="evenodd" d="{KEY}"/></svg>'
            '<span class="op-boe" aria-hidden="true">BOE</span><span class="op-pg" aria-hidden="true">playground</span>'
            f'</{tag}>')

INSTR = ["Oboe", "Oboe d'amore", "Cor anglais", "Bass oboe", "Musette"]
FORCES = ["Solo", "Solo with electronics", "Oboe and piano", "Duo (other)", "Trio", "Wind quintet",
          "Double reed ensemble", "Chamber ensemble", "With voice", "With orchestra",
          "With tape or fixed media", "Other"]
IDIOM = ["Contemporary concert music", "Jazz", "Film", "Games", "Ambient", "Improvised", "Other"]
TECH = [("Multiphonics", "Multiphonics"), ("Pitch bend and microtones", "Pitch bend / microtones"),
        ("Glissando", "Glissando"), ("Harmonics", "Harmonics"), ("Timbre fingerings", "Timbre fingerings"),
        ("Trills and tremolos", "Trills / tremolos"), ("Vibrato", "Vibrato"), ("Articulation", "Articulation"),
        ("Air sounds", "Air sounds"), ("Key clicks", "Key clicks"),
        ("Voice and breath", "Voice / circular breathing"), ("Special techniques", "Other special techniques"),
        ("None or conventional writing", "None, conventional writing")]
USE = [("Perform", "I would be glad if you performed it"), ("Record", "You may record excerpts and publish them"),
       ("Feature", "You may feature it in a post, with my name"), ("Score page", "You may show a page of the score")]

def pills(name, items, kind='checkbox'):
    out = []
    for it in items:
        v, lab = it if isinstance(it, tuple) else (it, it)
        out.append(f'<label class="pill"><input type="{kind}" name="{name}" value="{html.escape(v, quote=True)}">'
                   f'<span>{html.escape(lab)}</span></label>')
    return '<div class="pills">' + ''.join(out) + '</div>'

def piece(n):
    P = f'Piece {n}'
    req = ' required' if n == 1 else ''
    hidden = '' if n == 1 else ' hidden'
    return f'''
      <fieldset class="piece" id="piece-{n}" data-n="{n}"{hidden}>
        <legend class="piece-legend">Piece {n}</legend>
        <div class="piece-sum" hidden></div>
        <div class="piece-body">
          <label class="f"><span class="k">Title of the work <b class="req">required</b></span>
            <input name="{P} title" type="text" autocomplete="off" enterkeyhint="next" data-req="title"{req}></label>
          <div class="f" role="group" aria-label="Instrument for piece {n}" data-req="instrument"><span class="k">Instrument <b class="req">required</b>
            <span class="hint">More than one if it doubles.</span></span>
            {pills(P + ' instrument', INSTR)}
          </div>

          <p class="opt-lead">Everything below is optional. Open what you have to hand, skip the rest.</p>

          <details class="more">
            <summary><span class="more-t">Year, length and forces</span><span class="more-c" aria-hidden="true"></span></summary>
            <div class="more-b">
              <div class="two">
                <label class="f"><span class="k">Year</span>
                  <input name="{P} year" type="number" inputmode="numeric" min="1600" max="2100" placeholder="2024"></label>
                <label class="f"><span class="k">Minutes</span>
                  <input name="{P} duration" type="number" inputmode="numeric" min="0" step="1" placeholder="8"></label>
              </div>
              <div class="f"><span class="k">Forces <span class="hint">Tick all that apply.</span></span>
                {pills(P + ' forces', FORCES)}
              </div>
              <label class="f"><span class="k">Spell out the formation</span>
                <input name="{P} formation" type="text" placeholder="cor anglais, accordion and live electronics"></label>
            </div>
          </details>

          <details class="more">
            <summary><span class="more-t">Idiom and publication</span><span class="more-c" aria-hidden="true"></span></summary>
            <div class="more-b">
              <div class="f"><span class="k">Idiom</span>
                {pills(P + ' idiom', IDIOM)}
              </div>
              <div class="f"><span class="k">Publication</span>
                {pills(P + ' publication', ["Published", "Self-published", "Unpublished"], 'radio')}
              </div>
              <label class="f" data-show-if="{P} publication=Published"><span class="k">Publisher</span>
                <input name="{P} publisher" type="text"></label>
              <label class="f"><span class="k">Prizes or awards <span class="hint">Has it won anything or been selected for anything?</span></span>
                <input name="{P} prizes" type="text"></label>
            </div>
          </details>

          <details class="more">
            <summary><span class="more-t">Techniques</span><span class="more-c" aria-hidden="true"></span></summary>
            <div class="more-b">
              <p class="hint hint-top">This is what makes the archive searchable by sound.</p>
              {pills(P + ' techniques', TECH)}
              <div class="f" data-show-if="{P} techniques=*!None or conventional writing"><span class="k">Does the score explain them? <span class="hint">A legend or performance note.</span></span>
                {pills(P + ' score legend', ["Yes", "No", "Partly"], 'radio')}
              </div>
            </div>
          </details>

          <details class="more">
            <summary><span class="more-t">Score and recording links</span><span class="more-c" aria-hidden="true"></span></summary>
            <div class="more-b">
              <label class="f"><span class="k">Score link</span>
                <input name="{P} score link" type="url" inputmode="url" autocapitalize="off" placeholder="https://"></label>
              <label class="f"><span class="k">Recording link</span>
                <input name="{P} recording link" type="url" inputmode="url" autocapitalize="off" placeholder="https://"></label>
            </div>
          </details>

          <details class="more more-dark">
            <summary><span class="more-t">How I may use it</span><span class="more-c" aria-hidden="true"></span></summary>
            <div class="more-b">
              <p class="hint hint-top">Tick nothing and the piece is only listed: title, year, forces, techniques and your links.</p>
              {pills(P + ' use', USE)}
              <label class="f" data-show-if="{P} use=Score page"><span class="k">Which page or bars?</span>
                <input name="{P} score page" type="text" placeholder="first page, or bars 12 to 28"></label>
            </div>
          </details>

          <details class="more">
            <summary><span class="more-t">A note for oboists</span><span class="more-c" aria-hidden="true"></span></summary>
            <div class="more-b">
              <label class="f"><span class="k">What should an oboist know about it? <span class="hint">One or two sentences. What nobody tells you until the first rehearsal.</span></span>
                <textarea name="{P} notes" rows="3"></textarea></label>
            </div>
          </details>

          <div class="piece-actions js-only">
            <button type="button" class="btn btn-ghost" data-done="{n}">Done with this piece</button>
            {'' if n == 1 else f'<button type="button" class="linkbtn" data-drop="{n}">Remove this piece</button>'}
          </div>
        </div>
      </fieldset>'''

GRAIN_W = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'>"
           "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/>"
           "<feColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 2.2 -1.1'/></filter>"
           "<rect width='100%' height='100%' filter='url(%23n)'/></svg>\")")
GRAIN_N = GRAIN_W.replace("0 0 0 0 1 0 0 0 0 1 0 0 0 0 1", "0 0 0 0 0 0 0 0 0 0.004 0 0 0 0 0.5")

CURSOR = ("url('data:image/svg+xml;utf8,<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"34\" height=\"34\"><g transform=\"rotate(-38 17 17)\">"
          "<path d=\"M13 2 h8 l-1 9 h-6 z\" fill=\"%23F5EBCB\"/><rect x=\"14\" y=\"10.6\" width=\"6\" height=\"6.4\" fill=\"%23141414\"/>"
          "<path d=\"M14 16.6 h6 v12 a3 3 0 0 1-6 0 z\" fill=\"%23D9B98E\"/><path d=\"M13 2 h8 l-1 9 h-6 z M14 16.6 h6 v12 a3 3 0 0 1-6 0 z\" fill=\"none\" stroke=\"%23000181\" stroke-width=\"1.1\"/></g></svg>') 17 3, auto")
CURSOR_P = ("url('data:image/svg+xml;utf8,<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"34\" height=\"34\"><g transform=\"rotate(-38 17 17)\">"
            "<path d=\"M13 2 h8 l-1 9 h-6 z\" fill=\"%23D0FFA4\"/><rect x=\"14\" y=\"10.6\" width=\"6\" height=\"6.4\" fill=\"%23006EE9\"/>"
            "<path d=\"M14 16.6 h6 v12 a3 3 0 0 1-6 0 z\" fill=\"%23D9B98E\"/><path d=\"M13 2 h8 l-1 9 h-6 z M14 16.6 h6 v12 a3 3 0 0 1-6 0 z\" fill=\"none\" stroke=\"%23000181\" stroke-width=\"1.3\"/></g></svg>') 17 3, pointer")

PAGE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Open Call — music for the oboe family</title>
<meta name="description" content="Add your pieces for oboe, oboe d'amore, cor anglais or bass oboe to a free public repertoire archive, searchable by technique. You decide how each piece may be used. Closes 31 January.">
<meta name="theme-color" content="#000181">
<meta name="robots" content="index, follow">
<meta property="og:type" content="website">
<meta property="og:site_name" content="The Oboe Playground">
<meta property="og:title" content="Open call: send me your pieces for the oboe family">
<meta property="og:description" content="A free, permanent, public archive of music for the oboe family, searchable by technique. No jury, no fee. Closes 31 January.">
<meta property="og:url" content="https://theoboeplayground.com/forms/">
<meta property="og:image" content="https://theoboeplayground.com/images/og-cover-key.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/images/favicon-key.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Roboto+Slab:wght@500;900&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<script>document.documentElement.classList.add('js')</script>
<style>
  /* Logotipo (chave dupla). Tudo em em: o tamanho vem do font-size do .op-logo. */
  .op-logo{display:inline-block;white-space:nowrap;line-height:1;text-decoration:none;color:inherit}
  .op-logo .op-the{font-family:'Roboto Slab',Georgia,serif;font-weight:500;font-size:max(.3em,9px);letter-spacing:.3em;margin-right:.5em;vertical-align:.45em;color:var(--op-the,currentColor)}
  .op-logo svg{display:inline-block;width:.71em;height:1.115em;vertical-align:-.405em;margin-right:.06em;color:var(--op-key,currentColor)}
  .op-logo .op-boe{font-family:'Roboto Slab',Georgia,serif;font-weight:900;letter-spacing:0;color:var(--op-key,currentColor)}
  .op-logo .op-pg{font-family:'Instrument Serif',Georgia,serif;font-style:italic;font-weight:400;font-size:1.04em;margin-left:.22em;color:var(--op-pg,currentColor)}

  :root{--navy:#000181;--lime:#D0FFA4;--blue:#006EE9;--cream:#F6F5EC;--cyan:#83E7FF;--ink-2:rgba(0,1,129,.72);--ink-3:rgba(0,1,129,.5);--line:rgba(0,1,129,.22)}
  *,*::before,*::after{box-sizing:border-box}
  html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
  body{margin:0;background:var(--cream);color:var(--navy);font-family:'Space Grotesk',system-ui,sans-serif;cursor:__CURSOR__}
  a,button,summary,label,input[type=file]{cursor:__CURSOR_P__}
  ::selection{background:var(--lime);color:var(--navy)}
  @keyframes wiggle{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}
  @keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
  @media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}html{scroll-behavior:auto}}
  .inner{max-width:680px;margin:0 auto}
  [hidden]{display:none!important}
  .js-only{display:none}
  .js .js-only{display:flex}

  /* ---------- Cabecalho: azul escuro, grao e manchas (como o site) ---------- */
  header.hero{position:relative;overflow:hidden;isolation:isolate;background:var(--navy);color:var(--cream);
    padding:calc(22px + env(safe-area-inset-top)) 20px clamp(40px,7vw,72px)}
  header.hero::before{content:"";position:absolute;inset:-20%;z-index:-2;
    background:radial-gradient(42% 46% at 6% 4%,rgba(0,110,233,.85),transparent 70%),
               radial-gradient(38% 40% at 100% 100%,rgba(131,231,255,.5),transparent 70%),
               radial-gradient(16% 20% at 92% 8%,rgba(208,255,164,.28),transparent 70%)}
  header.hero::after{content:"";position:absolute;inset:0;z-index:-1;background-image:__GRAIN_W__;opacity:.22;pointer-events:none}
  .top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:clamp(34px,7vw,64px)}
  .closes{font-size:.6rem;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:var(--navy);background:var(--lime);border-radius:100px;padding:7px 12px;white-space:nowrap}
  .eyebrow{margin:0 0 12px;font-size:.62rem;font-weight:600;letter-spacing:.24em;text-transform:uppercase;color:var(--cyan)}
  h1{margin:0;font-family:'Roboto Slab',Georgia,serif;font-weight:900;font-size:clamp(2.6rem,11vw,5.2rem);line-height:.9;letter-spacing:-.02em;color:var(--lime)}
  h1 .serif{display:block;font-family:'Instrument Serif',Georgia,serif;font-style:italic;font-weight:400;font-size:1.08em;line-height:.95;letter-spacing:-.01em;color:var(--cream)}
  .intro{margin:20px 0 0;max-width:46ch;font-size:1rem;line-height:1.6;color:rgba(246,245,236,.82);text-wrap:pretty}
  .stickers{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}
  .sticker{font-size:.6rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--navy);background:var(--cream);border-radius:100px;padding:8px 13px}
  .sticker:nth-child(2){background:var(--cyan);rotate:2deg}
  .sticker:nth-child(odd){rotate:-2deg}
  .cta{display:flex;flex-wrap:wrap;align-items:center;gap:12px 18px;margin-top:28px}
  .cta small{font-size:.78rem;color:rgba(246,245,236,.66)}

  /* ---------- Botoes ---------- */
  .btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:52px;padding:0 28px;border-radius:100px;border:1.5px solid transparent;
    font:600 .68rem/1 'Space Grotesk',sans-serif;letter-spacing:.18em;text-transform:uppercase;text-decoration:none;transition:background .25s,transform .25s,gap .25s}
  .btn-lime{background:var(--lime);color:var(--navy)}
  .btn-lime:hover{background:var(--cyan);gap:16px}
  .btn-navy{background:var(--navy);color:var(--cream)}
  .btn-navy:hover{background:var(--blue);gap:16px}
  .btn-ghost{background:transparent;border-color:var(--navy);color:var(--navy)}
  .btn-ghost:hover{background:var(--lime)}
  .btn:active{transform:scale(.98)}
  .btn[disabled]{opacity:.45}
  .linkbtn{background:none;border:none;padding:10px 4px;font:500 .82rem 'Space Grotesk',sans-serif;color:var(--blue);text-decoration:underline;text-underline-offset:3px}
  :focus-visible{outline:2.5px solid var(--blue);outline-offset:3px}

  /* ---------- Formulario ---------- */
  main{padding:0 20px}
  .form-wrap{padding:clamp(28px,5vw,56px) 0 clamp(48px,8vw,80px)}
  .steps{position:sticky;top:0;z-index:5;margin:0 -20px;padding:12px 20px 10px;background:rgba(246,245,236,.94);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
  .steps ol{display:flex;gap:6px;margin:0;padding:0;list-style:none;max-width:680px;margin:0 auto}
  .steps li{flex:1;font-size:.58rem;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--ink-3)}
  .steps li::before{content:"";display:block;height:4px;border-radius:4px;background:var(--line);margin-bottom:7px;transition:background .3s}
  .steps li.on{color:var(--navy)}
  .steps li.on::before{background:var(--navy)}
  .steps li.done::before{background:var(--blue)}
  .steps li.done{color:var(--blue)}
  .no-js-note{display:none}

  .step{animation:rise .35s ease both}
  .step-h{margin:28px 0 6px;font-family:'Roboto Slab',Georgia,serif;font-weight:900;font-size:clamp(1.7rem,6vw,2.4rem);line-height:1;letter-spacing:-.01em}
  .step-h i{font-family:'Instrument Serif',Georgia,serif;font-weight:400;font-size:1.12em;color:var(--blue)}
  .step-p{margin:0 0 6px;font-size:.95rem;line-height:1.6;color:var(--ink-2)}
  fieldset{border:0;margin:0;padding:0;min-width:0}
  .f{display:flex;flex-direction:column;gap:8px;margin-top:22px}
  .k{font-size:.66rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--navy)}
  .req{font-weight:600;letter-spacing:.06em;text-transform:none;font-size:.74rem;color:var(--blue);margin-left:4px}
  .opt{font-weight:400;letter-spacing:0;text-transform:none;font-size:.78rem;color:var(--ink-3);margin-left:4px}
  .hint{display:block;margin-top:5px;font-size:.84rem;font-weight:400;letter-spacing:0;text-transform:none;color:var(--ink-3);line-height:1.5}
  .hint-top{margin:4px 0 12px}
  input[type=text],input[type=email],input[type=url],input[type=number],textarea{
    width:100%;min-height:52px;padding:13px 15px;border-radius:14px;border:1.5px solid rgba(0,1,129,.3);background:rgba(255,255,255,.55);
    color:var(--navy);font:400 16px/1.4 'Space Grotesk',sans-serif;outline:none;transition:border-color .2s,box-shadow .2s;-webkit-appearance:none;appearance:none}
  input::placeholder,textarea::placeholder{color:rgba(0,1,129,.35)}
  input:focus,textarea:focus{border-color:var(--blue);box-shadow:0 0 0 3px rgba(0,110,233,.15)}
  textarea{resize:vertical;line-height:1.55}
  input[type=number]{-moz-appearance:textfield}
  input[type=number]::-webkit-inner-spin-button,input[type=number]::-webkit-outer-spin-button{-webkit-appearance:none;margin:0}
  .two{display:grid;grid-template-columns:1fr 1fr;gap:0 14px}
  .invalid input,.invalid textarea{border-color:#C2185B;box-shadow:0 0 0 3px rgba(194,24,91,.12)}
  .err{margin:6px 0 0;font-size:.84rem;font-weight:500;color:#C2185B}

  .pills{display:flex;flex-wrap:wrap;gap:8px}
  .pill{position:relative;display:inline-flex}
  .pill input{position:absolute;opacity:0;inset:0;width:100%;height:100%;margin:0}
  .pill span{display:inline-flex;align-items:center;min-height:44px;padding:10px 16px;border-radius:100px;border:1.5px solid rgba(0,1,129,.3);
    background:rgba(255,255,255,.4);font-size:.9rem;font-weight:500;line-height:1.25;color:var(--navy);transition:background .2s,border-color .2s,transform .2s}
  .pill:hover span{border-color:var(--blue)}
  .pill input:checked + span{background:var(--lime);border-color:var(--navy)}
  .pill input:checked + span::before{content:"✓";margin-right:7px;font-weight:700}
  .pill input:focus-visible + span{outline:2.5px solid var(--blue);outline-offset:2px}
  .invalid .pill span{border-color:#C2185B}

  .opt-lead{margin:30px 0 10px;font-size:.88rem;line-height:1.5;color:var(--ink-3)}
  details.more{border-top:1px solid var(--line)}
  details.more:last-of-type{border-bottom:1px solid var(--line)}
  details.more > summary{list-style:none;display:flex;align-items:center;gap:12px;min-height:56px;padding:6px 2px;font-size:1rem;font-weight:500}
  details.more > summary::-webkit-details-marker{display:none}
  details.more > summary::before{content:"+";flex:0 0 28px;height:28px;border-radius:50%;border:1.5px solid var(--navy);display:flex;align-items:center;justify-content:center;font-size:1rem;line-height:1;transition:transform .25s,background .25s}
  details.more[open] > summary::before{transform:rotate(45deg);background:var(--lime)}
  .more-t{flex:1}
  .more-c{font-size:.66rem;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--blue)}
  .more-b{padding:0 0 22px}
  .more-b > .f:first-child{margin-top:4px}
  details.more-dark .more-b{background:var(--navy);color:var(--cream);border-radius:18px;padding:16px 16px 20px;margin-bottom:16px}
  details.more-dark .hint{color:rgba(246,245,236,.66)}
  details.more-dark .k{color:var(--lime)}
  details.more-dark .pill span{background:transparent;border-color:rgba(246,245,236,.4);color:var(--cream)}
  details.more-dark .pill input:checked + span{background:var(--lime);border-color:var(--lime);color:var(--navy)}
  details.more-dark input[type=text]{background:rgba(246,245,236,.08);border-color:rgba(246,245,236,.35);color:var(--cream)}
  details.more-dark input::placeholder{color:rgba(246,245,236,.4)}

  .piece{margin-top:26px}
  .piece-legend{padding:0;font-family:'Instrument Serif',Georgia,serif;font-style:italic;font-size:1.5rem;color:var(--blue)}
  .js .piece-legend{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
  .js .piece{border:1.5px solid var(--navy);border-radius:22px;padding:6px 18px 18px;background:rgba(255,255,255,.35)}
  .piece-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:12px 0 0}
  .piece-no{font-size:.62rem;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:var(--blue)}
  .piece-actions{flex-wrap:wrap;align-items:center;gap:6px 16px;margin-top:22px}
  .js .piece.closed{padding:0;background:transparent;border-color:var(--line)}
  .piece-sum{display:flex;align-items:center;gap:14px;padding:14px 16px}
  .piece-sum .ps-txt{flex:1;min-width:0}
  .piece-sum .ps-t{display:block;font-family:'Instrument Serif',Georgia,serif;font-style:italic;font-size:1.3rem;line-height:1.15;overflow-wrap:anywhere}
  .piece-sum .ps-m{display:block;margin-top:3px;font-size:.8rem;color:var(--ink-3)}
  .piece-sum .ps-n{flex:0 0 34px;height:34px;border-radius:50%;background:var(--lime);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:.85rem}
  .add-piece{width:100%;margin-top:14px;border-style:dashed}
  .add-note{margin:8px 0 0;font-size:.82rem;color:var(--ink-3);text-align:center}

  .nav{display:flex;flex-direction:row-reverse;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;margin-top:34px}
  .nav .btn-navy,.nav .btn-lime{flex:1 1 auto;max-width:360px}

  .review{margin:18px 0 0;padding:0;list-style:none;border-top:1.5px solid var(--navy)}
  .review li{display:flex;align-items:center;gap:12px;padding:12px 0;border-bottom:1px solid var(--line)}
  .review .rv-t{flex:1;min-width:0;font-family:'Instrument Serif',Georgia,serif;font-style:italic;font-size:1.2rem;overflow-wrap:anywhere}
  .review .rv-t small{display:block;font-family:'Space Grotesk',sans-serif;font-style:normal;font-size:.8rem;color:var(--ink-3)}
  .toggle{display:flex;gap:14px;align-items:flex-start;padding:16px 0;border-bottom:1px solid var(--line)}
  .toggle input{flex:0 0 auto;width:24px;height:24px;margin:1px 0 0;accent-color:var(--navy)}
  .toggle b{display:block;font-weight:500;font-size:.98rem}
  .toggle span{display:block;margin-top:3px;font-size:.84rem;line-height:1.45;color:var(--ink-3)}
  .file{display:block;border:1.5px dashed rgba(0,1,129,.4);border-radius:16px;padding:14px}
  input[type=file]{width:100%;font:400 .9rem 'Space Grotesk',sans-serif;color:var(--ink-2)}
  input[type=file]::file-selector-button{font:600 .62rem 'Space Grotesk',sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--cream);background:var(--navy);border:0;border-radius:100px;padding:12px 16px;margin-right:12px}
  .hp{position:absolute;left:-9999px}
  .after{margin:14px 0 0;font-size:.84rem;color:var(--ink-3)}
  .draft{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;margin:18px 0 0;padding:12px 16px;border-radius:14px;background:var(--lime);font-size:.86rem}
  .saved{margin:10px 0 0;font-size:.76rem;color:var(--ink-3);min-height:1em}
  .send-err{margin:12px 0 0;padding:12px 14px;border-radius:12px;background:rgba(194,24,91,.08);color:#C2185B;font-size:.88rem}

  .thanks{padding:clamp(36px,8vw,70px) 0;text-align:left;animation:rise .4s ease both}
  .thanks .big{font-family:'Roboto Slab',Georgia,serif;font-weight:900;font-size:clamp(2.2rem,9vw,3.6rem);line-height:.95;margin:0}
  .thanks .big i{display:block;font-family:'Instrument Serif',Georgia,serif;font-weight:400;color:var(--blue)}
  .thanks p{font-size:1rem;line-height:1.6;color:var(--ink-2);max-width:44ch}

  /* Sem JavaScript: o formulario aparece inteiro, como antes. */
  html:not(.js) .steps{display:none}
  html:not(.js) .step[hidden]{display:block!important}
  html:not(.js) .nav{display:none}
  html:not(.js) .no-js-note{display:block}

  /* ---------- Sobre a open call ---------- */
  .about{padding:clamp(48px,8vw,80px) 0;border-top:1.5px solid var(--navy)}
  .about h2{margin:0;font-family:'Instrument Serif',Georgia,serif;font-weight:400;font-size:clamp(1.9rem,6vw,2.8rem);line-height:1;letter-spacing:-.01em}
  .about h2 i{color:var(--blue)}
  .lede{margin:16px 0 0;font-size:1rem;line-height:1.7;color:var(--ink-2);text-wrap:pretty}
  .lede strong{color:var(--navy);font-weight:600}
  .facts{margin:26px 0 0;border-top:1.5px solid var(--navy)}
  .fact{display:grid;grid-template-columns:minmax(90px,30%) 1fr;gap:14px;padding:13px 0;border-bottom:1px solid var(--line)}
  .fact dt{font-size:.6rem;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--blue);padding-top:3px}
  .fact dd{margin:0;font-size:.9rem;line-height:1.55;color:var(--ink-2)}
  .hi{display:flex;align-items:flex-end;gap:14px;margin-top:30px}
  .hi span{width:64px;height:64px;border-radius:50%;background:var(--blue);display:flex;align-items:center;justify-content:center;font-family:'Instrument Serif',serif;font-style:italic;font-size:1.4rem;color:var(--cream);flex-shrink:0;animation:wiggle 6s ease-in-out infinite}
  .hi p{margin:0 0 6px;font-family:'Instrument Serif',serif;font-style:italic;font-size:1.05rem;color:var(--ink-2);max-width:300px}

  footer{position:relative;isolation:isolate;overflow:hidden;background:var(--navy);color:var(--cream);padding:28px 20px calc(28px + env(safe-area-inset-bottom))}
  footer::after{content:"";position:absolute;inset:0;z-index:-1;background-image:__GRAIN_W__;opacity:.18;pointer-events:none}
  footer .inner{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:center}
  footer .fr{font-size:.72rem;color:rgba(246,245,236,.55)}

  @media (min-width:700px){
    header.hero,main{padding-left:40px;padding-right:40px}
    .steps{margin:0 -40px;padding-left:40px;padding-right:40px}
    .js .piece{padding:8px 26px 24px}
  }
  @media (max-width:420px){
    .two{grid-template-columns:1fr 1fr}
    .nav{flex-direction:column;align-items:stretch}
    .nav .btn-navy,.nav .btn-lime{max-width:none;width:100%}
    .nav .linkbtn{align-self:center}
  }
</style>
</head>
<body>

<header class="hero">
  <div class="inner">
    <div class="top">
      __LOGO_HEAD__
      <span class="closes" data-t="ocCloses">Closes 31 Jan</span>
    </div>
    <p class="eyebrow" data-t="ocEyebrow">Open call for repertoire</p>
    <h1><span data-t="ocTitle1">SEND ME</span><span class="serif" data-t="ocTitle2">your pieces</span></h1>
    <p class="intro" data-t="ocIntro">A free, permanent, public list of music for the oboe family, searchable by technique. Published, unpublished, premiered once and waiting for the next time. All of it belongs here.</p>
    <div class="stickers" data-t="ocStickers" data-t-kind="stickers">
      <span class="sticker">no jury, no fee</span>
      <span class="sticker">free forever</span>
      <span class="sticker">as many pieces as you like</span>
    </div>
    <div class="cta">
      <a class="btn btn-lime" href="#start">Start <span aria-hidden="true">→</span></a>
      <small data-t="ocCtaNote">About 3 minutes. Only a title and an instrument are required.</small>
    </div>
  </div>
</header>

<main>
  <div class="inner form-wrap" id="start">

    <form name="open-call" method="POST" data-netlify="true" netlify-honeypot="bot-field" enctype="multipart/form-data" novalidate>
      <input type="hidden" name="form-name" value="open-call">
      <p class="hp"><label>Leave this empty: <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>

      <nav class="steps" aria-label="Progress">
        <ol>
          <li data-step-dot="1" class="on">1 · You</li>
          <li data-step-dot="2">2 · Pieces</li>
          <li data-step-dot="3">3 · Send</li>
        </ol>
      </nav>

      <div class="draft" id="draft" hidden>
        <span>Picked up where you left off.</span>
        <button type="button" class="linkbtn" id="draftClear" style="padding:4px 0">Start over</button>
      </div>

      <!-- Passo 1 -->
      <section class="step" data-step="1" aria-labelledby="h-you">
        <h2 class="step-h" id="h-you">First, <i>you</i></h2>
        <p class="step-p">So I know whose music it is, and where to reply.</p>
        <fieldset>
          <legend class="hp">You</legend>
          <label class="f"><span class="k">Your name <b class="req">required</b></span>
            <input name="Composer" type="text" required autocomplete="name" autocapitalize="words" enterkeyhint="next" placeholder="As it appears on your scores"></label>
          <label class="f"><span class="k">Email <b class="req">required</b>
            <span class="hint">For my reply. Never published unless you say so at the end.</span></span>
            <input name="Email" type="email" required autocomplete="email" inputmode="email" autocapitalize="off" spellcheck="false" enterkeyhint="next" placeholder="you@somewhere.com"></label>
          <div class="two">
            <label class="f"><span class="k">Country <span class="opt">optional</span></span>
              <input name="Country" type="text" autocomplete="country-name" enterkeyhint="next"></label>
            <label class="f"><span class="k">Website <span class="opt">optional</span></span>
              <input name="Website" type="url" inputmode="url" autocomplete="url" autocapitalize="off" spellcheck="false" enterkeyhint="done" placeholder="https://"></label>
          </div>
        </fieldset>
        <div class="nav">
          <button type="button" class="btn btn-navy" data-next="2">Next: your pieces <span aria-hidden="true">→</span></button>
        </div>
      </section>

      <!-- Passo 2 -->
      <section class="step" data-step="2" aria-labelledby="h-pieces" hidden>
        <h2 class="step-h" id="h-pieces">Your <i>pieces</i></h2>
        <p class="step-p">One at a time. Add as many as you like, up to six per send.</p>
__PIECES__
        <div class="js-only" style="flex-direction:column">
          <button type="button" class="btn btn-ghost add-piece" id="addPiece">+ Add another piece</button>
          <p class="add-note" id="addNote">Up to six in one send. More than that, send the form again.</p>
        </div>
        <div class="nav">
          <button type="button" class="btn btn-navy" data-next="3">Next: check and send <span aria-hidden="true">→</span></button>
          <button type="button" class="linkbtn" data-back="1">← Back</button>
        </div>
      </section>

      <!-- Passo 3 -->
      <section class="step" data-step="3" aria-labelledby="h-send" hidden>
        <h2 class="step-h" id="h-send">Check and <i>send</i></h2>
        <ul class="review" id="review"></ul>

        <fieldset style="margin-top:22px">
          <legend class="k" style="margin-bottom:2px">Two last things <span class="opt">both optional</span></legend>
          <label class="toggle"><input type="checkbox" name="Contact consent" value="Yes">
            <span style="margin:0;color:inherit;font-size:inherit"><b>Link my name to my contact</b><span>Your website, or your email if there is no website, shown with your entries.</span></span></label>
          <label class="toggle"><input type="checkbox" name="Future consent" value="Yes">
            <span style="margin:0;color:inherit;font-size:inherit"><b>Tell me about readings and recordings</b><span>I may write if I would like to play or record something of yours.</span></span></label>
        </fieldset>

        <details class="more" style="margin-top:8px">
          <summary><span class="more-t">Attach a page of a score</span><span class="more-c" aria-hidden="true"></span></summary>
          <div class="more-b">
            <p class="hint hint-top">Only for a piece where you allowed it. One file, PDF or image, up to 8 MB. Links are enough for everything else.</p>
            <label class="file"><input name="Score page file" type="file" accept=".pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg"></label>
            <label class="f"><span class="k">Which piece is it for?</span>
              <input name="Score page file belongs to" type="text" placeholder="title of the piece"></label>
          </div>
        </details>

        <p class="no-js-note after">Only the name, email, title and instrument are required.</p>
        <div class="send-err" id="sendErr" role="alert" hidden></div>
        <div class="nav" style="display:flex">
          <button class="btn btn-lime" type="submit" id="sendBtn">Send it in <span aria-hidden="true">→</span></button>
          <button type="button" class="linkbtn" data-back="2">← Back</button>
        </div>
        <p class="after" data-t="ocAfter">You will get a reply from me, not an autoresponder. It may take a few days.</p>
      </section>

      <p class="saved" id="saved" aria-live="polite"></p>
    </form>

    <div class="thanks" id="thanks" hidden tabindex="-1">
      <p class="big">Got it.<i>Thank you.</i></p>
      <p id="thanksTxt">Your pieces are in. I will write back myself, so give me a few days.</p>
      <div class="cta" style="margin-top:22px">
        <button type="button" class="btn btn-navy" id="again">Send more pieces</button>
        <a class="linkbtn" href="/preview">Visit the Playground</a>
      </div>
    </div>
  </div>

  <section class="about" aria-labelledby="h-about">
    <div class="inner">
      <p class="eyebrow" style="color:var(--blue)">What this is</p>
      <h2 id="h-about" data-t="ocAboutTitle">Thought of everything the oboe could do, then went looking for <i>the archive</i>?</h2>
      <p class="lede" data-t="ocAboutBody">That is what I am building, with the people who wrote the pieces. A list of repertoire for the oboe family that is <strong>free, permanent and public</strong>, searchable by technique. A composer looking for pieces that use multiphonics finds yours. An oboist looking for something new to play finds yours.</p>
      <dl class="facts" data-t="ocFacts" data-t-kind="facts">
        <div class="fact"><dt>Instruments</dt><dd>Oboe, oboe d'amore, cor anglais, bass oboe, musette</dd></div>
        <div class="fact"><dt>Forces</dt><dd>Solo, with piano, duo, trio, wind quintet, double reeds, chamber, orchestra, electronics. Any formation that includes one of the instruments above</dd></div>
        <div class="fact"><dt>Idiom</dt><dd>Contemporary concert music, jazz, film, games, ambient, improvised</dd></div>
        <div class="fact"><dt>Status</dt><dd>Published, self-published, unpublished. All the same to me</dd></div>
        <div class="fact"><dt>How many</dt><dd>Up to six pieces in one go. One form, one send</dd></div>
        <div class="fact"><dt>What it is not</dt><dd>A competition. No jury, no fee, no ranking</dd></div>
      </dl>
      <div class="hi">
        <span>hi!</span>
        <p data-t="ocHi">You say how each piece may be used. Tick nothing and it is simply listed.</p>
      </div>
    </div>
  </section>
</main>

<footer>
  <div class="inner">
    __LOGO_FOOT__
    <span class="fr" data-t="ocFooter">© Patrícia Pinheiro · Open call for repertoire</span>
  </div>
</footer>

<script>
/* Open call: passos, pecas que fecham num resumo, rascunho guardado no aparelho
   e envio sem sair da pagina. Sem JavaScript o formulario funciona inteiro. */
(function () {
  var form = document.querySelector('form[name="open-call"]');
  var MAX = 6, KEY = 'op-opencall-draft-v1';
  var steps = [].slice.call(form.querySelectorAll('.step'));
  var dots = [].slice.call(form.querySelectorAll('[data-step-dot]'));
  var current = 1;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  function piece(n) { return document.getElementById('piece-' + n); }
  function shownPieces() { return $$('.piece', form).filter(function (p) { return !p.hidden; }); }
  function val(name) {
    var els = form.elements[name]; if (!els) return '';
    if (els.length !== undefined && !els.tagName) {
      return [].filter.call(els, function (e) { return e.checked; }).map(function (e) { return e.value; }).join(', ');
    }
    return els.type === 'checkbox' || els.type === 'radio' ? (els.checked ? els.value : '') : els.value.trim();
  }

  /* ---------- passos ---------- */
  function go(n, focus) {
    current = n;
    steps.forEach(function (s) { s.hidden = Number(s.dataset.step) !== n; });
    dots.forEach(function (d) {
      var k = Number(d.dataset.stepDot);
      d.classList.toggle('on', k === n); d.classList.toggle('done', k < n);
      if (k === n) d.setAttribute('aria-current', 'step'); else d.removeAttribute('aria-current');
    });
    if (n === 3) buildReview();
    var top = document.getElementById('start').getBoundingClientRect().top + window.scrollY;
    window.scrollTo({ top: top, behavior: 'smooth' });
    if (focus !== false) { var h = steps[n - 1].querySelector('.step-h'); h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); }
    save();
  }

  /* ---------- erros ---------- */
  function clearErr(box) { box.classList.remove('invalid'); var e = box.querySelector(':scope > .err'); if (e) e.remove(); }
  function setErr(box, msg) {
    clearErr(box); box.classList.add('invalid');
    var p = document.createElement('p'); p.className = 'err'; p.setAttribute('role', 'alert'); p.textContent = msg; box.appendChild(p);
  }
  form.addEventListener('input', function (e) { var b = e.target.closest('.f'); if (b) clearErr(b); });
  form.addEventListener('change', function (e) { var b = e.target.closest('.f'); if (b) clearErr(b); });

  function checkStep1() {
    var bad = [];
    var n = form.elements['Composer'], m = form.elements['Email'];
    if (!n.value.trim()) { setErr(n.closest('.f'), 'Your name, please.'); bad.push(n); }
    if (!m.value.trim()) { setErr(m.closest('.f'), 'An email, so I can reply.'); bad.push(m); }
    else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(m.value.trim())) { setErr(m.closest('.f'), 'That email looks incomplete.'); bad.push(m); }
    var w = form.elements['Website'];
    if (w.value.trim() && !/^https?:\/\//i.test(w.value.trim())) w.value = 'https://' + w.value.trim();
    return bad;
  }
  function checkPiece(p) {
    var bad = [], n = p.dataset.n;
    var t = form.elements['Piece ' + n + ' title'];
    if (!t.value.trim()) { setErr(t.closest('.f'), 'The title, please.'); bad.push(t); }
    var g = p.querySelector('[data-req="instrument"]');
    if (!val('Piece ' + n + ' instrument')) { setErr(g, 'Which instrument? Tick at least one.'); bad.push(g.querySelector('input')); }
    $$('input[type=url]', p).forEach(function (u) { if (u.value.trim() && !/^https?:\/\//i.test(u.value.trim())) u.value = 'https://' + u.value.trim(); });
    return bad;
  }
  function focusFirst(bad) {
    if (!bad.length) return;
    var el = bad[0];
    var d = el.closest('details'); if (d) d.open = true;
    var p = el.closest('.piece'); if (p && p.classList.contains('closed')) openPiece(Number(p.dataset.n));
    el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    setTimeout(function () { el.focus({ preventScroll: true }); }, 350);
  }

  form.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.next) {
      var to = Number(b.dataset.next), bad = [];
      if (to === 2) bad = checkStep1();
      if (to === 3) {
        shownPieces().forEach(function (p) { if (!bad.length) bad = checkPiece(p); });
        if (!bad.length) shownPieces().forEach(function (p) { closePiece(Number(p.dataset.n)); });
      }
      if (bad.length) return focusFirst(bad);
      go(to);
    }
    if (b.dataset.back) go(Number(b.dataset.back));
    if (b.dataset.done) {
      var p = piece(b.dataset.done), bad2 = checkPiece(p);
      if (bad2.length) return focusFirst(bad2);
      closePiece(Number(b.dataset.done));
      p.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
    if (b.dataset.edit) openPiece(Number(b.dataset.edit), true);
    if (b.dataset.goedit) { go(2, false); openPiece(Number(b.dataset.goedit), true); }
    if (b.dataset.drop) dropPiece(Number(b.dataset.drop));
  });

  /* ---------- pecas ---------- */
  function summaryOf(n) {
    var t = val('Piece ' + n + ' title') || 'Untitled';
    var meta = [val('Piece ' + n + ' instrument'), val('Piece ' + n + ' year')].filter(Boolean).join(' · ');
    return { t: t, m: meta };
  }
  function closePiece(n) {
    var p = piece(n), s = summaryOf(n), sum = p.querySelector('.piece-sum');
    sum.innerHTML = '';
    var num = document.createElement('span'); num.className = 'ps-n'; num.textContent = n;
    var tx = document.createElement('span'); tx.className = 'ps-txt';
    var a = document.createElement('span'); a.className = 'ps-t'; a.textContent = s.t;
    var m = document.createElement('span'); m.className = 'ps-m'; m.textContent = s.m;
    tx.appendChild(a); tx.appendChild(m);
    var ed = document.createElement('button'); ed.type = 'button'; ed.className = 'linkbtn'; ed.dataset.edit = n; ed.textContent = 'Edit';
    ed.setAttribute('aria-label', 'Edit piece ' + n);
    sum.appendChild(num); sum.appendChild(tx); sum.appendChild(ed);
    sum.hidden = false; p.querySelector('.piece-body').hidden = true; p.classList.add('closed');
    refresh();
  }
  function openPiece(n, scroll) {
    shownPieces().forEach(function (p) {
      var k = Number(p.dataset.n);
      if (k !== n && !p.classList.contains('closed') && !checkPiece(p).length) closePiece(k);
    });
    var p = piece(n);
    p.querySelector('.piece-sum').hidden = true; p.querySelector('.piece-body').hidden = false; p.classList.remove('closed');
    $$('.err', p).forEach(function (e) { e.remove(); }); $$('.invalid', p).forEach(function (e) { e.classList.remove('invalid'); });
    if (scroll) setTimeout(function () { p.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 30);
    refresh();
  }
  function fields(n) { return $$('input, textarea', piece(n)); }
  function rename(name, from, to) { return name.replace('Piece ' + from + ' ', 'Piece ' + to + ' '); }
  function copyPiece(from, to) {
    fields(to).forEach(function (el) {
      var src = $$('[name="' + rename(el.name, to, from) + '"]', piece(from)).filter(function (x) { return x.value === el.value || (x.type !== 'checkbox' && x.type !== 'radio'); })[0];
      if (el.type === 'checkbox' || el.type === 'radio') el.checked = !!(src && src.checked);
      else el.value = src ? src.value : '';
    });
  }
  function clearPiece(n) { fields(n).forEach(function (el) { if (el.type === 'checkbox' || el.type === 'radio') el.checked = false; else el.value = ''; }); }
  function dropPiece(n) {
    var shown = shownPieces().length;
    var s = summaryOf(n);
    if (val('Piece ' + n + ' title') && !confirm('Remove "' + s.t + '" from this send?')) return;
    var states = {};
    for (var k = n; k < shown; k++) { copyPiece(k + 1, k); states[k] = piece(k + 1).classList.contains('closed'); }
    clearPiece(shown); piece(shown).hidden = true;
    for (var j = n; j < shown; j++) { if (states[j]) closePiece(j); else openPiece(j); }
    syncShowIf(); counts(); refresh(); save();
  }
  function refresh() {
    var shown = shownPieces().length, add = $('#addPiece'), note = $('#addNote');
    var anyOpen = shownPieces().some(function (p) { return !p.classList.contains('closed'); });
    add.hidden = shown >= MAX;
    note.textContent = shown >= MAX ? 'That is six. For more, send the form again.' : (anyOpen ? 'Finish this one first, or add another and come back.' : 'Up to six in one send.');
  }
  $('#addPiece').addEventListener('click', function () {
    var shown = shownPieces();
    var last = shown[shown.length - 1];
    if (last && !last.classList.contains('closed')) {
      var bad = checkPiece(last); if (bad.length) return focusFirst(bad);
      closePiece(Number(last.dataset.n));
    }
    var n = shown.length + 1; if (n > MAX) return;
    var p = piece(n); p.hidden = false; openPiece(n);
    setTimeout(function () { p.scrollIntoView({ behavior: 'smooth', block: 'start' }); p.querySelector('input').focus({ preventScroll: true }); }, 60);
    save();
  });

  /* contagem do que foi preenchido em cada seccao opcional */
  function counts() {
    $$('details.more').forEach(function (d) {
      var names = {};
      $$('input, textarea', d).forEach(function (el) {
        if (el.type === 'file') { if (el.files && el.files.length) names[el.name] = 1; return; }
        if ((el.type === 'checkbox' || el.type === 'radio') ? el.checked : el.value.trim()) names[el.name] = 1;
      });
      var c = Object.keys(names).length, out = d.querySelector('.more-c');
      if (out) out.textContent = c ? (c === 1 ? '1 added' : c + ' added') : '';
    });
  }
  /* campos que so aparecem quando fazem sentido */
  function syncShowIf() {
    $$('[data-show-if]').forEach(function (box) {
      var rule = box.getAttribute('data-show-if'), i = rule.indexOf('='), name = rule.slice(0, i), want = rule.slice(i + 1);
      var picked = $$('[name="' + name + '"]', form).filter(function (e) { return e.checked; }).map(function (e) { return e.value; });
      var on = want.indexOf('*!') === 0 ? picked.some(function (v) { return v !== want.slice(2); }) : picked.indexOf(want) > -1;
      box.hidden = !on;
    });
  }
  form.addEventListener('change', function () { syncShowIf(); counts(); });
  form.addEventListener('input', counts);

  /* Enter no telemovel passa ao campo seguinte em vez de enviar */
  form.addEventListener('keydown', function (e) {
    if (e.key !== 'Enter' || e.target.tagName !== 'INPUT' || e.target.type === 'submit') return;
    e.preventDefault();
    var list = $$('input[type=text],input[type=email],input[type=url],input[type=number]', steps[current - 1]).filter(function (x) { return x.offsetParent; });
    var i = list.indexOf(e.target);
    if (list[i + 1]) list[i + 1].focus(); else e.target.blur();
  });

  /* ---------- revisao ---------- */
  function buildReview() {
    var ul = $('#review'); ul.innerHTML = '';
    var who = document.createElement('li');
    who.innerHTML = '<span class="rv-t"></span><button type="button" class="linkbtn" data-back="1">Edit</button>';
    who.querySelector('.rv-t').textContent = val('Composer');
    var sm = document.createElement('small'); sm.textContent = [val('Email'), val('Country')].filter(Boolean).join(' · ');
    who.querySelector('.rv-t').appendChild(sm); ul.appendChild(who);
    shownPieces().forEach(function (p) {
      var n = Number(p.dataset.n), s = summaryOf(n);
      var li = document.createElement('li');
      li.innerHTML = '<span class="rv-t"></span><button type="button" class="linkbtn">Edit</button>';
      li.querySelector('.rv-t').textContent = s.t;
      var m = document.createElement('small'); m.textContent = s.m; li.querySelector('.rv-t').appendChild(m);
      li.querySelector('button').dataset.goedit = n;
      ul.appendChild(li);
    });
    var f = form.elements['Score page file belongs to'];
    if (!f.value && shownPieces().length === 1) f.placeholder = summaryOf(1).t;
  }

  /* ---------- rascunho no aparelho ---------- */
  var tSave;
  function save() {
    clearTimeout(tSave);
    tSave = setTimeout(function () {
      try {
        var data = { step: current, shown: shownPieces().length, v: {} };
        $$('input, textarea', form).forEach(function (el) {
          if (!el.name || el.type === 'file' || el.type === 'hidden' || el.name === 'bot-field') return;
          if (el.type === 'checkbox' || el.type === 'radio') { if (el.checked) (data.v[el.name] = data.v[el.name] || []).push(el.value); }
          else if (el.value) data.v[el.name] = el.value;
        });
        localStorage.setItem(KEY, JSON.stringify(data));
        $('#saved').textContent = 'Draft saved on this device.';
      } catch (e) {}
    }, 400);
  }
  function restore() {
    var data;
    try { data = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { return; }
    if (!data || !data.v || !Object.keys(data.v).length) return;
    for (var k = 2; k <= Math.min(MAX, data.shown || 1); k++) piece(k).hidden = false;
    $$('input, textarea', form).forEach(function (el) {
      var v = data.v[el.name]; if (v === undefined || el.type === 'file') return;
      if (el.type === 'checkbox' || el.type === 'radio') el.checked = [].concat(v).indexOf(el.value) > -1;
      else el.value = v;
    });
    shownPieces().forEach(function (p, i, all) {
      var n = Number(p.dataset.n);
      if (i < all.length - 1 && val('Piece ' + n + ' title')) closePiece(n);
    });
    $('#draft').hidden = false;
  }
  form.addEventListener('input', save);
  form.addEventListener('change', save);
  $('#draftClear').addEventListener('click', function () {
    try { localStorage.removeItem(KEY); } catch (e) {}
    location.reload();
  });

  /* ---------- envio ---------- */
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var bad = checkStep1();
    if (bad.length) { go(1, false); return setTimeout(function () { focusFirst(bad); }, 300); }
    var bp = [];
    shownPieces().forEach(function (p) { if (!bp.length) bp = checkPiece(p); });
    if (bp.length) { go(2, false); return setTimeout(function () { focusFirst(bp); }, 300); }
    var file = form.elements['Score page file'];
    var err = $('#sendErr'); err.hidden = true;
    if (file.files[0] && file.files[0].size > 8 * 1024 * 1024) {
      err.textContent = 'That file is over 8 MB. Pick a smaller one, or remove it and send the link instead.'; err.hidden = false; return;
    }
    var btn = $('#sendBtn'); btn.disabled = true; btn.firstChild.textContent = 'Sending… ';
    fetch(form.getAttribute('action') || location.pathname, { method: 'POST', body: new FormData(form) })
      .then(function (r) {
        if (!r.ok) throw new Error(r.status);
        try { localStorage.removeItem(KEY); } catch (x) {}
        var n = shownPieces().length, name = val('Composer').split(' ')[0];
        $('#thanksTxt').textContent = (name ? 'Thank you, ' + name + '. ' : '') + (n === 1 ? 'Your piece is in.' : 'Your ' + n + ' pieces are in.') + ' ' + ((typeof OP_T === 'object' && OP_T.ocThanks && OP_T.ocThanks.trim()) || 'I will write back myself, so give me a few days.');
        form.hidden = true; var t = $('#thanks'); t.hidden = false;
        document.getElementById('start').scrollIntoView({ behavior: 'smooth' }); t.focus({ preventScroll: true });
      })
      .catch(function () {
        err.textContent = 'That did not go through. Check your connection and press send again. Nothing you typed is lost.'; err.hidden = false;
      })
      .then(function () { btn.disabled = false; btn.firstChild.textContent = 'Send it in '; });
  });
  $('#again').addEventListener('click', function () {
    var keep = { Composer: val('Composer'), Email: val('Email'), Country: val('Country'), Website: val('Website') };
    form.reset();
    for (var k in keep) form.elements[k].value = keep[k];
    for (var i = 2; i <= MAX; i++) piece(i).hidden = true;
    openPiece(1); syncShowIf(); counts();
    $('#thanks').hidden = true; form.hidden = false; $('#sendErr').hidden = true;
    go(2);
  });

  restore();
  syncShowIf(); counts(); refresh();
  if (location.hash === '#start') document.getElementById('start').scrollIntoView();
})();
</script>

</body>
</html>
'''

from site_texts import LOADER
PAGE = PAGE.replace('</body>', LOADER + '\n</body>')
out = (PAGE.replace('__CURSOR__', CURSOR).replace('__CURSOR_P__', CURSOR_P)
       .replace('__GRAIN_W__', GRAIN_W)
       .replace('__LOGO_HEAD__', logo('--op-key:#D0FFA4;--op-the:#F6F5EC;--op-pg:#F6F5EC', '1.25rem'))
       .replace('__LOGO_FOOT__', logo('--op-key:#D0FFA4;--op-the:#F6F5EC;--op-pg:#83E7FF', '1.15rem'))
       .replace('__PIECES__', ''.join(piece(n) for n in range(1, 7))))
assert '__' not in out.replace('__proto__', ''), [l for l in out.splitlines() if '__' in l][:3]
open(OUT, 'w', encoding='utf-8').write(out)
print('ok', len(out))
