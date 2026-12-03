const quickRoute = document.getElementById("quick-route");
function openQuickRoute() {
  quickRoute.open = true;
}
document.getElementById("open-quick").addEventListener("click", openQuickRoute);
if (location.hash === "#quick") openQuickRoute();
window.addEventListener("hashchange", () => {
  if (location.hash === "#quick") openQuickRoute();
});
