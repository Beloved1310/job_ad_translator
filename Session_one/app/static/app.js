// app.js: the page's behaviour. Plain JavaScript, no framework, no build step.
//
// WHAT IS IN HERE
//   Helpers       $(id) finds an element. el() makes one (always as text, never as HTML).
//                 normalise() lower-cases and squashes spaces, like normalise() in checks.py.
//   Buttons       loadSample()       fills the box with samples/sample_job_ad.txt.
//                 translate()        POSTs the advert to /api/translate and shows the result.
//                 showSavedResult()  loads samples/sample_result.json when the model is down.
//                 editAdvert()       swaps back from the result to the inputs.
//   Showing       showResult() fills in the role, the Must/Nice lists, the terms and
//                 the token counts, then fades the inputs out and the result in.
//                 fillRequirements(), fillTerms(), fillPredictions() each fill one part.
//                 showError(), setLoading(), updateCharCount() handle page state.
//   Fading        fadeOut(), fadeIn(), wait(): the swap between inputs and result.
//
// HOW IT CONNECTS
//   Talks to the server only through POST /api/translate (main.py) and the /samples files.
//   The page never sees the API key, and never checks the model's answer: all checking
//   happens on the server. The only check here is "Predict first", against the advert text.
//
// SOFTWARE SKILL -> AI ENGINEERING
//   Ordinary front-end work. One AI-specific habit: show where each answer came from
//   (the quotes, the ok/flagged badges) so people can judge the output for themselves.

// Short helper to find an element by id.
const $ = (id) => document.getElementById(id);

// Make an element with optional class and text. Using textContent means
// anything the model returns is shown as text, never run as HTML.
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

// Same idea as normalise() in checks.py: lower case, single spaces.
function normalise(text) {
  return text.toLowerCase().split(/\s+/).filter(Boolean).join(" ");
}

// ---------- Buttons ----------

async function loadSample() {
  const response = await fetch("/samples/sample_job_ad.txt");
  $("advert").value = await response.text();
  updateCharCount();
}

async function translate() {
  hide("error");
  hide("results");
  setLoading(true);
  try {
    const response = await fetch("/api/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ advert: $("advert").value }),
      // Give up a little after the server's own 60 second model timeout.
      signal: AbortSignal.timeout(65000),
    });
    const body = await response.json();
    if (!response.ok) {
      showError(body.error || "Something went wrong.");
      return;
    }
    showResult(body, false);
  } catch (error) {
    showError("We could not reach the server, or it took too long. You can view a saved example instead.");
  } finally {
    setLoading(false);
  }
}

async function showSavedResult() {
  const response = await fetch("/samples/sample_result.json");
  hide("error");
  await showResult(await response.json(), true);
}

// ---------- Showing things ----------

async function showResult(result, isSaved) {
  $("saved-note").hidden = !isSaved;
  $("role").textContent = result.role;
  $("what-they-do").textContent = result.what_they_do;

  const must = result.requirements.filter((r) => r.type === "must");
  const nice = result.requirements.filter((r) => r.type === "nice");
  fillRequirements($("must-list"), must);
  fillRequirements($("nice-list"), nice);
  $("must-count").textContent = must.length;
  $("nice-count").textContent = nice.length;
  fillTerms(result.terms);
  fillPredictions();

  const u = result.usage;
  $("usage").textContent =
    `Tokens in: ${u.input_tokens} · Tokens out: ${u.output_tokens} · Time: ${u.time_ms} ms`;

  // Inputs fade away first, then the result fades in at the top of the screen.
  await fadeOut("inputs");
  window.scrollTo(0, 0);
  fadeIn("results");
}

// "Edit advert": swap back from the result to the inputs.
async function editAdvert() {
  await fadeOut("results");
  fadeIn("inputs");
  $("advert").focus();
}

// ---------- Fading ----------

// Match the 0.4s transition in style.css. Skip the wait if the user asked for less motion.
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const FADE_MS = reduceMotion ? 0 : 400;

function wait(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function fadeOut(id) {
  const node = $(id);
  if (node.hidden) return;
  node.classList.add("fading-out");
  await wait(FADE_MS);
  node.hidden = true;
  node.classList.remove("fading-out");
}

function fadeIn(id) {
  const node = $(id);
  node.classList.add("fading-in");
  node.hidden = false;
  // Wait one frame so the browser draws the faded start, then fade to fully visible.
  requestAnimationFrame(() => {
    requestAnimationFrame(() => node.classList.remove("fading-in"));
  });
}

function fillRequirements(list, requirements) {
  list.replaceChildren();
  if (requirements.length === 0) {
    list.append(el("li", "muted", "None listed."));
  }
  for (const req of requirements) {
    const item = el("li", req.grounded ? "" : "is-flagged");
    // "ok" if the quote was found in the advert, "flagged" if not.
    const badge = req.grounded ? el("span", "badge ok", "ok") : el("span", "badge flagged", "flagged");
    item.append(badge, el("strong", "", req.requirement), el("q", "", req.quote));
    list.append(item);
  }
}

function fillTerms(terms) {
  const list = $("terms-list");
  list.replaceChildren();
  for (const t of terms) {
    // Each term is a button (<summary>) that drops down its explanation when clicked.
    // <details> does the open/close for us, and works with the keyboard too.
    const known = !t.explanation.startsWith("Not in our lookup");
    const term = el("details", known ? "term" : "term unknown");
    term.append(el("summary", "", t.term), el("p", "", t.explanation));
    list.append(term);
  }
}

// Compare the user's guesses with the advert text itself.
function fillPredictions() {
  const guesses = $("predictions").value.split(",").map((g) => g.trim()).filter(Boolean);
  $("prediction-panel").hidden = guesses.length === 0;
  const advert = normalise($("advert").value);
  const list = $("prediction-list");
  list.replaceChildren();
  for (const guess of guesses) {
    const found = advert.includes(normalise(guess));
    const badge = found ? el("span", "badge ok", "in advert") : el("span", "badge missing", "not in advert");
    const item = el("li");
    item.append(badge, el("span", "", guess));
    list.append(item);
  }
}

function showError(message) {
  $("error-message").textContent = message;
  show("error");
}

function setLoading(isLoading) {
  $("translate").disabled = isLoading;
  $("translate").textContent = isLoading ? "Translating..." : "Translate";
  $("loading").hidden = !isLoading;
}

function updateCharCount() {
  $("char-count").textContent = `${$("advert").value.length.toLocaleString()} characters`;
}

function show(id) { $(id).hidden = false; }
function hide(id) { $(id).hidden = true; }

// ---------- Wire up the page ----------

$("load-sample").addEventListener("click", loadSample);
$("translate").addEventListener("click", translate);
$("show-saved").addEventListener("click", showSavedResult);
$("edit-advert").addEventListener("click", editAdvert);
$("advert").addEventListener("input", updateCharCount);
