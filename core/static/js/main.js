// core/static/js/main.js
document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("hamburgerBtn");
  const nav = document.getElementById("primaryNav");
  if(btn && nav){
    btn.addEventListener("click", () => {
      nav.classList.toggle("open");
    });
  }
});
