document.addEventListener("DOMContentLoaded", () => {
  const dateInput = document.querySelector('input[name="date"]');
  if (!dateInput) return;
  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);
  dateInput.min = new Date(tomorrow.getTime() - tomorrow.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  dateInput.addEventListener("change", () => {
    if (!dateInput.value) return;
    const weekday = new Date(dateInput.value + "T12:00:00").getDay();
    if (weekday === 0 || weekday === 6) {
      alert("Les rendez-vous sont disponibles du lundi au vendredi.");
      dateInput.value = "";
    }
  });
});
