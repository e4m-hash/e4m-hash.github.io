// Obsidian의 인용문과 링크되지 않은 본문 그림만 보완한다.
(() => {
  const names = {
    note: "참고", info: "정보", tip: "팁", success: "완료", warning: "주의",
    danger: "위험", error: "오류", question: "질문", example: "예시",
    abstract: "요약", quote: "인용", todo: "할 일", failure: "실패", bug: "버그"
  };

  function decorateCallout(quote) {
    const first = quote.querySelector(":scope > p:first-child")?.firstChild;
    if (first?.nodeType !== Node.TEXT_NODE) return;
    const match = first.data.match(/^\[!([\w-]+)\][+-]?[ \t]*([^\n]*)\n?/);
    if (!match) return;
    const kind = match[1].toLowerCase();
    const label = document.createElement("strong");
    label.textContent = match[2].trim() || names[kind] || kind;
    first.deleteData(0, match[0].length);
    first.before(label);
    quote.classList.add("note-callout");
    quote.dataset.kind = kind;
  }

  function openImage(image) {
    const modal = document.createElement("dialog");
    modal.id = "note-image";
    modal.setAttribute("aria-label", image.alt || "그림 확대");
    const close = document.createElement("button");
    close.type = "button";
    close.textContent = "닫기 ×";
    const full = new Image();
    full.alt = image.alt;
    full.src = image.currentSrc || image.src;
    modal.append(close, full);
    document.body.append(modal);
    modal.addEventListener("click", () => modal.close());
    modal.addEventListener("close", () => modal.remove(), { once: true });
    modal.showModal();
  }

  function enhance() {
    const article = document.querySelector("article.md-typeset");
    if (!article) return;
    article.querySelectorAll("blockquote").forEach(decorateCallout);
    if (!window.HTMLDialogElement) return;
    article.querySelectorAll("img:not(.zoomable)").forEach(image => {
      if (image.closest("a, button, .twemoji, .mermaid, pre")) return;
      image.classList.add("zoomable");
      image.tabIndex = 0;
      image.setAttribute("role", "button");
      image.setAttribute("aria-haspopup", "dialog");
      image.setAttribute("aria-label", (image.alt || "그림") + " 확대");
      image.addEventListener("click", () => openImage(image));
      image.addEventListener("keydown", event => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          openImage(image);
        }
      });
    });
  }

  if (typeof document$ !== "undefined") document$.subscribe(enhance);
  else enhance();
})();
