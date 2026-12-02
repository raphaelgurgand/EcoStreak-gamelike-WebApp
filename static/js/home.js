// Page d'accueil : calculateur d'impact + menu adapté si l'utilisateur est connecté
const perDayInput = document.getElementById("per-day");
const perDayError = document.getElementById("per-day-error");
const impactResult = document.getElementById("impact-result");

function updateImpact() {
  const perDay = Number(perDayInput.value);
  if (!Number.isInteger(perDay) || perDay < 1 || perDay > 500) {
    perDayError.textContent = "Enter a number between 1 and 500.";
    perDayInput.setAttribute("aria-invalid", "true");
    impactResult.textContent = "";
    return;
  }
  perDayError.textContent = "";
  perDayInput.setAttribute("aria-invalid", "false");
  impactResult.textContent =
    "In a month : " + perDay * 30 + " pieces of garbage. In a year : " + perDay * 365 + ".";
}

perDayInput.addEventListener("input", updateImpact);
document.getElementById("impact-form").addEventListener("submit", function (event) {
  event.preventDefault();
});
updateImpact();

if (getSession() !== null) {
  document.getElementById("nav-auth").innerHTML = '<a href="../../templates/dashboard.html">My dashboard</a>';
  document.getElementById("nav-cta").hidden = true;
}
