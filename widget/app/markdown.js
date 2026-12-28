/* Safe markdown subset renderer for Ask Zalvantic answers.
 *
 * The renderer builds DOM nodes directly and never assigns model text to
 * innerHTML. Supported: headings, paragraphs, ordered/unordered lists, bold,
 * italic, inline code, fenced code blocks, links, and pipe tables.
 */
(function () {
  "use strict";

  if (window.AskZalvanticMarkdown) {
    return;
  }

  var SVG_NS = "http://www.w3.org/2000/svg";

  function svgIcon(paths) {
    var svg = document.createElementNS(SVG_NS, "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("focusable", "false");
    svg.setAttribute("class", "icon icon-sm");
    paths.forEach(function (d) {
      var path = document.createElementNS(SVG_NS, "path");
      path.setAttribute("d", d);
      svg.appendChild(path);
    });
    return svg;
  }

  var COPY_PATHS = [
    "M8 8h12v12H8z",
    "M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"
  ];
  var CHECK_PATHS = ["M20 6 9 17l-5-5"];

  function safeUrl(raw) {
    var url = String(raw || "").trim();

    if (/^https?:\/\//i.test(url) || /^mailto:/i.test(url)) {
      return url;
    }

    if (/^\/[^/]/.test(url) || /^#[A-Za-z0-9_-]+$/.test(url)) {
      return url;
    }

    return null;
  }

  function copyText(text, done) {
    var settled = false;

    function finish(ok) {
      if (settled) {
        return;
      }

      settled = true;
      done(ok);
    }

    function legacyCopy() {
      try {
        var area = document.createElement("textarea");
        area.value = text;
        area.setAttribute("readonly", "");
        area.style.position = "fixed";
        area.style.opacity = "0";
        document.body.appendChild(area);
        area.select();
        var ok = document.execCommand("copy");
        document.body.removeChild(area);
        finish(ok);
      } catch (error) {
        finish(false);
      }
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      var timer = window.setTimeout(legacyCopy, 800);

      navigator.clipboard.writeText(text).then(
        function () {
          window.clearTimeout(timer);
          finish(true);
        },
        function () {
          window.clearTimeout(timer);
          legacyCopy();
        }
      );
      return;
    }

    legacyCopy();
  }

  function buildCitationChip(ref) {
    var chip = document.createElement("button");
    chip.type = "button";
    chip.className = "citation-chip";
    chip.setAttribute("data-ref", ref);
    chip.setAttribute("aria-label", "Source " + ref);
    chip.textContent = ref;
    return chip;
  }

  function renderInline(text) {
    var frag = document.createDocumentFragment();
    var buffer = "";
    var i = 0;

    function flush() {
      if (buffer) {
        frag.appendChild(document.createTextNode(buffer));
        buffer = "";
      }
    }

    while (i < text.length) {
      var ch = text.charAt(i);

      if (ch === "`") {
        var codeEnd = text.indexOf("`", i + 1);

        if (codeEnd !== -1) {
          flush();
          var code = document.createElement("code");
          code.className = "md-code-inline";
          code.textContent = text.slice(i + 1, codeEnd);
          frag.appendChild(code);
          i = codeEnd + 1;
          continue;
        }
      }

      if (ch === "*" && text.charAt(i + 1) === "*") {
        var boldEnd = text.indexOf("**", i + 2);

        if (boldEnd !== -1 && boldEnd > i + 2) {
          flush();
          var strong = document.createElement("strong");
          strong.appendChild(renderInline(text.slice(i + 2, boldEnd)));
          frag.appendChild(strong);
          i = boldEnd + 2;
          continue;
        }
      }

      if (ch === "*") {
        var italicEnd = text.indexOf("*", i + 1);

        if (italicEnd !== -1 && italicEnd > i + 1) {
          flush();
          var em = document.createElement("em");
          em.appendChild(renderInline(text.slice(i + 1, italicEnd)));
          frag.appendChild(em);
          i = italicEnd + 1;
          continue;
        }
      }

      if (ch === "[") {
        var rest = text.slice(i);
        var link = rest.match(/^\[([^\]]+)\]\(([^)]+)\)/);

        if (link) {
          flush();
          var href = safeUrl(link[2]);

          if (href) {
            var anchor = document.createElement("a");
            anchor.href = href;
            anchor.target = "_blank";
            anchor.rel = "noopener noreferrer";
            anchor.appendChild(renderInline(link[1]));
            frag.appendChild(anchor);
          } else {
            frag.appendChild(document.createTextNode(link[1]));
          }

          i += link[0].length;
          continue;
        }

        var citation = rest.match(/^\[(\d+)\]/);

        if (citation) {
          flush();
          frag.appendChild(buildCitationChip(citation[1]));
          i += citation[0].length;
          continue;
        }
      }

      buffer += ch;
      i += 1;
    }

    flush();
    return frag;
  }

  function buildCodeBlock(code, language, options) {
    var wrapper = document.createElement("div");
    wrapper.className = "code-block";

    var header = document.createElement("div");
    header.className = "code-block-header";

    var label = document.createElement("span");
    label.className = "code-lang";
    label.textContent = language || "Code";

    var copyButton = document.createElement("button");
    copyButton.type = "button";
    copyButton.className = "code-copy";
    copyButton.setAttribute("aria-label", "Copy code");
    copyButton.appendChild(svgIcon(COPY_PATHS));

    copyButton.addEventListener("click", function () {
      copyText(code, function (ok) {
        if (!ok) {
          return;
        }

        copyButton.replaceChildren(svgIcon(CHECK_PATHS));
        copyButton.classList.add("is-copied");
        copyButton.setAttribute("aria-label", "Copied");
        copyButton.title = "Copied";

        if (options && options.onAnnounce) {
          options.onAnnounce("Code copied.");
        }

        window.setTimeout(function () {
          copyButton.replaceChildren(svgIcon(COPY_PATHS));
          copyButton.classList.remove("is-copied");
          copyButton.setAttribute("aria-label", "Copy code");
          copyButton.removeAttribute("title");
        }, 1500);
      });
    });

    header.appendChild(label);
    header.appendChild(copyButton);

    var pre = document.createElement("pre");
    pre.className = "code-pre";
    var codeEl = document.createElement("code");
    codeEl.textContent = code;
    pre.appendChild(codeEl);

    wrapper.appendChild(header);
    wrapper.appendChild(pre);
    return wrapper;
  }

  function isTableSeparator(line) {
    return (
      line.indexOf("|") !== -1 &&
      line.indexOf("-") !== -1 &&
      /^\s*\|?[\s:|-]+\|?\s*$/.test(line)
    );
  }

  function splitRow(line) {
    var trimmed = line.trim().replace(/^\|/, "").replace(/\|$/, "");
    return trimmed.split("|").map(function (cell) {
      return cell.trim();
    });
  }

  function buildTable(headerLine, bodyLines) {
    var scroll = document.createElement("div");
    scroll.className = "table-scroll";

    var table = document.createElement("table");
    var thead = document.createElement("thead");
    var headRow = document.createElement("tr");

    splitRow(headerLine).forEach(function (cell) {
      var th = document.createElement("th");
      th.appendChild(renderInline(cell));
      headRow.appendChild(th);
    });

    thead.appendChild(headRow);
    table.appendChild(thead);

    if (bodyLines.length) {
      var tbody = document.createElement("tbody");

      bodyLines.forEach(function (line) {
        var row = document.createElement("tr");
        splitRow(line).forEach(function (cell) {
          var td = document.createElement("td");
          td.appendChild(renderInline(cell));
          row.appendChild(td);
        });
        tbody.appendChild(row);
      });

      table.appendChild(tbody);
    }

    scroll.appendChild(table);
    return scroll;
  }

  function isBlockStart(line, nextLine) {
    if (!line.trim()) {
      return true;
    }

    if (/^\s*```/.test(line)) {
      return true;
    }

    if (/^\s{0,3}#{1,6}\s+/.test(line)) {
      return true;
    }

    if (/^\s*[-*+]\s+/.test(line) || /^\s*\d+[.)]\s+/.test(line)) {
      return true;
    }

    if (/^\s*>\s?/.test(line)) {
      return true;
    }

    if (/^\s{0,3}([-*_])(\s*\1){2,}\s*$/.test(line)) {
      return true;
    }

    if (
      line.indexOf("|") !== -1 &&
      nextLine &&
      isTableSeparator(nextLine)
    ) {
      return true;
    }

    return false;
  }

  function render(text, options) {
    var fragment = document.createDocumentFragment();
    var lines = String(text == null ? "" : text).replace(/\r\n/g, "\n").split("\n");
    var i = 0;

    while (i < lines.length) {
      var line = lines[i];

      if (!line.trim()) {
        i += 1;
        continue;
      }

      var fence = line.match(/^\s*```(\S*)\s*$/);

      if (fence) {
        var language = fence[1] || "";
        var codeLines = [];
        i += 1;

        while (i < lines.length) {
          if (/^\s*```\s*$/.test(lines[i])) {
            i += 1;
            break;
          }

          codeLines.push(lines[i]);
          i += 1;
        }

        fragment.appendChild(buildCodeBlock(codeLines.join("\n"), language, options));
        continue;
      }

      var heading = line.match(/^\s{0,3}(#{1,6})\s+(.*)$/);

      if (heading) {
        var level = heading[1].length;
        var headingEl = document.createElement(level <= 2 ? "h3" : "h4");
        headingEl.className = "md-heading";
        headingEl.appendChild(renderInline(heading[2].trim()));
        fragment.appendChild(headingEl);
        i += 1;
        continue;
      }

      if (/^\s{0,3}([-*_])(\s*\1){2,}\s*$/.test(line)) {
        fragment.appendChild(document.createElement("hr"));
        i += 1;
        continue;
      }

      if (
        line.indexOf("|") !== -1 &&
        i + 1 < lines.length &&
        isTableSeparator(lines[i + 1])
      ) {
        var headerLine = line;
        i += 2;
        var bodyLines = [];

        while (i < lines.length && lines[i].trim() && lines[i].indexOf("|") !== -1) {
          bodyLines.push(lines[i]);
          i += 1;
        }

        fragment.appendChild(buildTable(headerLine, bodyLines));
        continue;
      }

      if (/^\s*[-*+]\s+/.test(line)) {
        var ul = document.createElement("ul");
        ul.className = "md-list";

        while (i < lines.length && /^\s*[-*+]\s+/.test(lines[i])) {
          var li = document.createElement("li");
          li.appendChild(renderInline(lines[i].replace(/^\s*[-*+]\s+/, "")));
          ul.appendChild(li);
          i += 1;
        }

        fragment.appendChild(ul);
        continue;
      }

      if (/^\s*\d+[.)]\s+/.test(line)) {
        var ol = document.createElement("ol");
        ol.className = "md-list";

        while (i < lines.length && /^\s*\d+[.)]\s+/.test(lines[i])) {
          var oli = document.createElement("li");
          oli.appendChild(renderInline(lines[i].replace(/^\s*\d+[.)]\s+/, "")));
          ol.appendChild(oli);
          i += 1;
        }

        fragment.appendChild(ol);
        continue;
      }

      if (/^\s*>\s?/.test(line)) {
        var quoteLines = [];

        while (i < lines.length && /^\s*>\s?/.test(lines[i])) {
          quoteLines.push(lines[i].replace(/^\s*>\s?/, ""));
          i += 1;
        }

        var quote = document.createElement("blockquote");
        quote.className = "md-quote";
        quote.appendChild(renderInline(quoteLines.join(" ")));
        fragment.appendChild(quote);
        continue;
      }

      var paragraphLines = [];

      while (
        i < lines.length &&
        lines[i].trim() &&
        !isBlockStart(lines[i], lines[i + 1])
      ) {
        paragraphLines.push(lines[i].trim());
        i += 1;
      }

      if (!paragraphLines.length) {
        paragraphLines.push(line.trim());
        i += 1;
      }

      var paragraph = document.createElement("p");
      paragraph.className = "md-paragraph";
      paragraph.appendChild(renderInline(paragraphLines.join(" ")));
      fragment.appendChild(paragraph);
    }

    return fragment;
  }

  window.AskZalvanticMarkdown = { render: render, copyText: copyText };
})();
