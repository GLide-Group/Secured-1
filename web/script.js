// سال جاری در فوتر
document.getElementById("year").textContent = new Date().getFullYear();

// زمان آخرین بازدید
document.getElementById("time").textContent =
    new Date().toLocaleString("fa-IR");

// بررسی وضعیت اتصال به GitHub Pages
const statusEl = document.getElementById("status");
statusEl.textContent = "✅ صفحه با موفقیت بارگذاری شد.";
statusEl.style.color = "#22c55e";