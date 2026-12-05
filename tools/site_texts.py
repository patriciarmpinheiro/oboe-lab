"""Textos editaveis da pagina inicial e da open call.
Uma so lista: daqui saem os campos do Studio e os valores por omissao."""
# (chave, rotulo no Studio, tipo F=linha / A=caixa, texto atual)
HOME = [
    ("homeEyebrow", "Etiqueta de topo", "F", "Opening soon"),
    ("homeTitle1", "Título, 1ª linha (maiúsculas)", "F", "BEING BUILT"),
    ("homeTitle2", "Título, 2ª linha (itálico)", "F", "one sound at a time"),
    ("homeCallEyebrow", "Cartão da open call · Etiqueta", "F", "Open call · closes 31 january"),
    ("homeCallTitle1", "Cartão da open call · Título, 1ª linha", "F", "YOUR PIECES"),
    ("homeCallTitle2", "Cartão da open call · Título, 2ª linha", "F", "in the archive"),
    ("homeCallBtn", "Cartão da open call · Botão", "F", "Add your pieces →"),
    ("homeFooter", "Rodapé", "F", "© Patrícia Pinheiro · Opening soon"),
    ("homeShout", "Frase em destaque", "A", "I am recording the techniques, one by one, and writing down what actually works."),
    ("homeBody", "Texto de apresentação", "A", "An interactive reference for composers and performers on the oboe and cor anglais: techniques with isolated sound, analysed multiphonics, fingerings and notation that holds up on the stand. It opens when there is enough inside to be worth your time."),
    ("homeCallBody", "Cartão da open call · Texto", "A", "The repertoire list for the oboe family is being built with the people who wrote the music. Add your pieces now and they are there on opening day. You decide, piece by piece, how each one may be used."),
    ("homeHi", "Balão «hi!»", "A", "Writing for oboe and need an answer before this opens? [Write to me](mailto:info@theoboeplayground.com) and I will answer."),
]
OC = [
    ("ocCloses", "Prazo (no canto do topo)", "F", "Closes 31 Jan"),
    ("ocEyebrow", "Etiqueta de topo", "F", "Open call for repertoire"),
    ("ocTitle1", "Título, 1ª linha (maiúsculas)", "F", "SEND ME"),
    ("ocTitle2", "Título, 2ª linha (itálico)", "F", "your pieces"),
    ("ocCtaNote", "Nota ao lado do botão Start", "F", "About 3 minutes. Only a title and an instrument are required."),
    ("ocAfter", "Nota por baixo do botão de enviar", "F", "You will get a reply from me, not an autoresponder. It may take a few days."),
    ("ocThanks", "Agradecimento depois de enviar (vem depois de «Thank you, Ana. Your piece is in.»)", "F", "I will write back myself, so give me a few days."),
    ("ocFooter", "Rodapé", "F", "© Patrícia Pinheiro · Open call for repertoire"),
    ("ocIntro", "Texto do topo", "A", "A free, permanent, public list of music for the oboe family, searchable by technique. Published, unpublished, premiered once and waiting for the next time. All of it belongs here."),
    ("ocStickers", "Autocolantes do topo — um por linha", "A", "no jury, no fee\nfree forever\nas many pieces as you like"),
    ("ocAboutTitle", "«What this is» · Título", "A", "Thought of everything the oboe could do, then went looking for *the archive*?"),
    ("ocAboutBody", "«What this is» · Texto", "A", "That is what I am building, with the people who wrote the pieces. A list of repertoire for the oboe family that is **free, permanent and public**, searchable by technique. A composer looking for pieces that use multiphonics finds yours. An oboist looking for something new to play finds yours."),
    ("ocFacts", "«What this is» · Factos — um por linha, no formato  nome | valor", "A",
     "Instruments | Oboe, oboe d'amore, cor anglais, bass oboe, musette\n"
     "Forces | Solo, with piano, duo, trio, wind quintet, double reeds, chamber, orchestra, electronics. Any formation that includes one of the instruments above\n"
     "Idiom | Contemporary concert music, jazz, film, games, ambient, improvised\n"
     "Status | Published, self-published, unpublished. All the same to me\n"
     "How many | Up to six pieces in one go. One form, one send\n"
     "What it is not | A competition. No jury, no fee, no ranking"),
    ("ocHi", "Balão «hi!»", "A", "You say how each piece may be used. Tick nothing and it is simply listed."),
]
DEFAULTS = {k: v for (k, _, _, v) in HOME + OC}

# Carregador partilhado pelas duas paginas. O texto escrito no HTML fica como
# esta; so e trocado quando o Studio tem um valor para aquela chave.
LOADER = r'''<script>
  /* Textos editaveis no Archive Studio (separador "Início + Open call").
     Vem de data/tecnicas.json; se falhar, fica o texto escrito aqui. */
  var OP_T = {};
  (function () {
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
    function fmt(s) {
      s = esc(s).trim();
      s = s.replace(/\[([^\]]+)\]\(((?:https?:|mailto:|\/)[^)\s]+)\)/g, '<a href="$2">$1</a>');
      s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>').replace(/\*([^*]+)\*/g, '<i>$1</i>');
      return s.replace(/\n+/g, '<br>');
    }
    function lines(s) { return String(s).split('\n').map(function (x) { return x.trim(); }).filter(Boolean); }
    fetch('https://raw.githubusercontent.com/patriciarmpinheiro/oboe-lab/main/data/tecnicas.json')
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        var t = d && d.texts; if (!t) return;
        OP_T = t;
        [].forEach.call(document.querySelectorAll('[data-t]'), function (el) {
          var v = t[el.getAttribute('data-t')];
          if (typeof v !== 'string' || !v.trim()) return;
          var kind = el.getAttribute('data-t-kind');
          if (kind === 'stickers') el.innerHTML = lines(v).map(function (x) { return '<span class="sticker">' + fmt(x) + '</span>'; }).join('');
          else if (kind === 'facts') el.innerHTML = lines(v).map(function (x) {
            var i = x.indexOf('|');
            return '<div class="fact"><dt>' + fmt(i < 0 ? x : x.slice(0, i)) + '</dt><dd>' + fmt(i < 0 ? '' : x.slice(i + 1)) + '</dd></div>';
          }).join('');
          else el.innerHTML = fmt(v);
        });
      })
      .catch(function () {});
  })();
</script>'''
