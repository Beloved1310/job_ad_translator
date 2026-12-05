// Job Ad Translator: the page's behaviour. Plain JavaScript, no framework.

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
  showResult(await response.json(), true);
}

// ---------- Showing things ----------

function showResult(result, isSaved) {
  $("saved-note").hidden = !isSaved;
  $("role").textContent = result.role;
  $("what-they-do").textContent = result.what_they_do;

  fillRequirements($("must-list"), result.requirements.filter((r) => r.type === "must"));
  fillRequirements($("nice-list"), result.requirements.filter((r) => r.type === "nice"));
  fillTerms(result.terms);
  fillPredictions();

  const u = result.usage;
  $("usage").textContent =
    `Tokens in: ${u.input_tokens} · Tokens out: ${u.output_tokens} · Time: ${u.time_ms} ms`;
  show("results");
}

function fillRequirements(list, requirements) {
  list.replaceChildren();
  if (requirements.length === 0) {
    list.append(el("li", "muted", "None listed."));
  }
  for (const req of requirements) {
    const item = el("li");
    // Green "ok" if the quote was found in the advert, amber "flagged" if not.
    const badge = req.grounded ? el("span", "badge ok", "ok") : el("span", "badge flagged", "flagged");
    item.append(badge, el("strong", "", req.requirement), el("q", "", req.quote));
    list.append(item);
  }
}

function fillTerms(terms) {
  const list = $("terms-list");
  list.replaceChildren();
  for (const t of terms) {
    list.append(el("dt", "", t.term), el("dd", "", t.explanation));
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
$("advert").addEventListener("input", updateCharCount);
