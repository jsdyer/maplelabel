const rounds = [...document.querySelectorAll(".round")];
const links = [...document.querySelectorAll(".round-links a")];
function show(jump) {
  const current = rounds.find(r => "#" + r.id === location.hash) || rounds[0];
  for (const r of rounds) r.hidden = r !== current;
  for (const a of links) {
    if (a.hash === "#" + current.id) a.setAttribute("aria-current", "step");
    else a.removeAttribute("aria-current");
  }
  if (jump) {
    current.querySelector("h2").focus({preventScroll:true});
    current.scrollIntoView({block:"start"});
  }
}
for (const r of rounds) {
  const choices = r.querySelector(".choices");
  const buttons = [...choices.querySelectorAll("button")];
  const correct = buttons[Number(r.dataset.answer)];
  choices.hidden = false;
  for (const button of buttons) button.onclick = () => {
    for (const b of buttons) b.setAttribute("aria-pressed", String(b === button));
    correct.classList.add("correct");
    r.querySelector(".feedback").textContent =
      (button === correct ? "That’s right. " : "The sources support this answer. ") + correct.textContent;
    r.querySelector("details").open = true;
  };
}
window.addEventListener("hashchange", () => show(true));
show(Boolean(location.hash));
