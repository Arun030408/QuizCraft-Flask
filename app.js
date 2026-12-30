// Small progressive enhancement: keep the selected answer visually highlighted.
document.querySelectorAll(".answer-option input").forEach((input) => {
  input.addEventListener("change", () => {
    document.querySelectorAll(".answer-option").forEach((option) => option.classList.remove("selected"));
    input.closest(".answer-option")?.classList.add("selected");
  });
});
