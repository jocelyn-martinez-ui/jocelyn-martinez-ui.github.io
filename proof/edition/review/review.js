const records = [...document.querySelectorAll(".brief")];
const choices = [...document.querySelectorAll(".tabs a")];

function selectRecord(scroll = false) {
  const record = records.find(item => "#" + item.id === location.hash) || records[0];
  for (const other of records) other.hidden = other !== record;
  for (const choice of choices) {
    if (choice.hash === "#" + record.id) choice.setAttribute("aria-current", "page");
    else choice.removeAttribute("aria-current");
  }
  if (scroll) record.scrollIntoView({block: "start"});
}
window.addEventListener("hashchange", () => selectRecord(true));
selectRecord();
for (const record of records) {
  const inputs = [...record.querySelectorAll("input")];
  const approve = record.querySelector(".approve");
  const reset = record.querySelector(".reset");
  const status = record.querySelector(".decision");
  for (const input of inputs) input.addEventListener("change", () => {
    const checked = inputs.filter(item => item.checked).length;
    approve.disabled = checked !== inputs.length;
    status.textContent = checked === inputs.length ? "Revision 02 is ready for your sample decision." : checked + " of 2 review checks complete.";
  });
  approve.addEventListener("click", () => {
    if (!inputs.every(item => item.checked)) return;
    inputs.forEach(item => item.disabled = true);
    approve.disabled = true;
    reset.hidden = false;
    status.textContent = "Sample approval recorded for revision 02 of this brief.";
    reset.focus();
  });
  reset.addEventListener("click", () => {
    inputs.forEach(item => {item.checked = false; item.disabled = false});
    approve.disabled = true;
    reset.hidden = true;
    status.textContent = "Awaiting review of revision 02.";
    inputs[0].focus();
  });
}
