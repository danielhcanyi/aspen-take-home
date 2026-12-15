let nextIndex = 1000; // avoids clashing with server-rendered row indices

function addRow(containerId, templateId) {
  const html = document.getElementById(templateId).innerHTML.replaceAll("__INDEX__", nextIndex++);
  document.getElementById(containerId).insertAdjacentHTML("beforeend", html);
}

document.getElementById("add-service").addEventListener("click", () => addRow("services", "service-template"));
document.getElementById("add-medication").addEventListener("click", () => addRow("medications", "medication-template"));

document.addEventListener("click", (e) => {
  if (!e.target.classList.contains("remove-row")) return;
  const row = e.target.closest(".row");
  // Services need at least one row.
  if (row.classList.contains("service-row") && document.querySelectorAll(".service-row").length <= 1) return;
  row.remove();
});
