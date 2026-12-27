// Decide which interface owns the page before starting the research client.
// Loading an educational guide must never query a scientific worker.
(() => {
  const isGuide = () =>
    /^(?:#(?:home|guides|vision|genetics|treatment|research|about|saved))?$/.test(
      location.hash,
    );
  const education = isGuide();
  window.addEventListener("hashchange", (event) => {
    if (education !== isGuide()) {
      event.stopImmediatePropagation();
      location.reload();
    }
  });
  if (!education) {
    document.querySelector("#guide-sheet").href = "/matrix/style.css";
    document.body.replaceChildren(document.querySelector("#matrix-ui").content);
    const script = document.createElement("script");
    script.type = "module";
    script.src = "/matrix/app.js";
    document.head.append(script);
    return;
  }
  const assets = ["learn-content.js", "learn.js"];
  for (const file of assets) {
    const script = document.createElement("script");
    script.async = false;
    script.src = "/matrix/" + file;
    script.onerror = () => {
      document.body.innerHTML =
        '<main><h1>Retina Lab</h1><p>Could not load these guides. <a href="/">Try again</a></p></main>';
    };
    document.head.append(script);
  }
})();
