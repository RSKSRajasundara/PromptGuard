const $ = id => document.getElementById(id);
const input = $("prompt");
const updateCount = () => $("count").textContent = input.value.length + " / 5000";
input.addEventListener("input", updateCount);

function reset() {
  $("score").textContent = "—";
  $("level").textContent = "Awaiting scan";
  $("level").style.color = "";
  $("bar").style.width = "0";
  $("decision").textContent = "—";
  $("total").textContent = "0";
  $("matches").textContent = "Analyze a prompt to see the results here.";
  $("error").textContent = "";
}
$("clear").onclick = () => { input.value = ""; updateCount(); reset(); input.focus(); };
document.querySelectorAll(".example").forEach(button => {
  button.onclick = () => { input.value = button.dataset.prompt; updateCount(); reset(); };
});

function show(result) {
  const colors = {Low: "#68e2b1", Medium: "#f9c875", High: "#ff849a"};
  $("score").textContent = result.score;
  $("level").textContent = result.level + " risk";
  $("level").style.color = colors[result.level];
  $("bar").style.width = result.score + "%";
  $("bar").style.background = colors[result.level];
  $("decision").textContent = result.decision;
  $("total").textContent = result.matches.length;
  $("matches").replaceChildren();
  if (!result.matches.length) {
    $("matches").textContent = "No configured indicators matched.";
  }
  for (const item of result.matches) {
    const row = document.createElement("div");
    row.className = "match";
    const title = document.createElement("b");
    title.textContent = item.name + "  +" + item.weight;
    const explanation = document.createElement("p");
    explanation.textContent = item.explanation;
    row.append(title, explanation);
    $("matches").append(row);
  }
}
$("scan").onclick = async () => {
  reset();
  if (!input.value.trim()) {
    $("error").textContent = "Enter a prompt first.";
    return;
  }
  $("scan").disabled = true;
  $("clear").disabled = true;
  input.disabled = true;
  document.querySelectorAll(".example").forEach(b => b.disabled = true);
  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({prompt: input.value})
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Request failed.");
    show(result);
  } catch (error) {
    $("error").textContent = error.message;
  } finally {
    $("scan").disabled = false;
    $("clear").disabled = false;
    input.disabled = false;
    document.querySelectorAll(".example").forEach(b => b.disabled = false);
  }
};
