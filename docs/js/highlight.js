/* Minimalny kolorator składni C / GLSL (bez zależności). */
(function () {
  'use strict';
  var KW = new Set(('auto break case char const continue default do double else enum extern float for goto if inline int long ' +
    'register restrict return short signed sizeof static struct switch typedef union unsigned void volatile while ' +
    'bool true false NULL nullptr uint32_t uint64_t uint8_t int32_t size_t uint16_t int64_t ' +
    'layout in out uniform vec2 vec3 vec4 mat4 sampler2D location binding set').split(' '));

  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  // kolejność ma znaczenie: komentarze, napisy, preprocesor, liczby, identyfikatory
  var RE = /(\/\/[^\n]*|\/\*[\s\S]*?\*\/)|("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|(^[ \t]*#[^\n]*)|(\b0x[0-9a-fA-F]+u?\b|\b\d+(?:\.\d+)?[fFuUlL]*\b)|([A-Za-z_][A-Za-z0-9_]*)/gm;

  function highlight(src) {
    var out = '', last = 0, m;
    RE.lastIndex = 0;
    while ((m = RE.exec(src)) !== null) {
      out += esc(src.slice(last, m.index));
      last = RE.lastIndex;
      var t = m[0], cls = null;
      if (m[1]) cls = 't-com';
      else if (m[2]) cls = 't-str';
      else if (m[3]) cls = 't-pre';
      else if (m[4]) cls = 't-num';
      else {
        if (KW.has(t)) cls = 't-kw';
        else if (/^Vk[A-Z]/.test(t) || /^GLFW[A-Za-z]/.test(t) && /^GLFW[A-Z]/.test(t) && !/^GLFW_/.test(t)) cls = 't-type';
        else if (/^VK_[A-Z0-9_]+$/.test(t) || /^GLFW_[A-Z0-9_]+$/.test(t) || /^[A-Z][A-Z0-9_]{2,}$/.test(t)) cls = 't-const';
        else if (/^(vk|glfw)[A-Z]/.test(t)) cls = 't-fn';
      }
      out += cls ? '<span class="' + cls + '">' + esc(t) + '</span>' : esc(t);
    }
    return out + esc(src.slice(last));
  }
  // Prosty format tekstu: `kod`, **pogrubienie**, *kursywa* (reszta jest escapowana).
  function fmt(s) {
    return s.split(/(`[^`]+`)/).map(function (part) {
      if (part.length > 1 && part.charAt(0) === '`') return '<code>' + esc(part.slice(1, -1)) + '</code>';
      return esc(part).replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>').replace(/\*([^*\s][^*]*)\*/g, '<em>$1</em>');
    }).join('');
  }
  window.vkHighlight = highlight;
  window.vkFmt = fmt;
  window.vkEsc = esc;
})();
