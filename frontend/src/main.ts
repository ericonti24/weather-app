import "./style.css"

// the shape of one row from /temps
type Temp = { day: string; min_c: number; avg_c: number; max_c: number };

document.querySelector<HTMLDivElement>("#app")!.innerHTML = `
  <h1>Phoenix temperatures</h1>
  <button id="load">Show data</button>
  <button id="fetch_new_data">Fetch new data</button>
  <button id="summary">Show summary</button>
  <button id="clear_page">Clear page</button>
  <p id="status"></p>
  <p id="summary_text"></p>
  <ul id="list"></ul>
`;

//show data button functionality
const button = document.querySelector<HTMLButtonElement>("#load")!;
const list = document.querySelector<HTMLUListElement>("#list")!;

button.addEventListener("click", async () => {
  const response = await fetch("http://localhost:8000/temps");
  const rows: Temp[] = await response.json();

  list.innerHTML = "";   // clear old items
  for (const row of rows) {
    const item = document.createElement("li");
    item.textContent = `${row.day}: low ${row.min_c}°C, average ${row.avg_c}°C, high ${row.max_c}°C`;
    list.appendChild(item);
  }
});

// fetch new data button and status line functionality
const fetch_data_btn = document.querySelector<HTMLButtonElement>("#fetch_new_data")!;
const status = document.querySelector<HTMLParagraphElement>("#status")!;

fetch_data_btn.addEventListener("click", async () => {
  status.textContent = "Fetching...";

  const response = await fetch("http://localhost:8000/ingest", {
    method: "POST",
  });

  if (!response.ok) {
    status.textContent = `Failed with status ${response.status}`;
    return;   // stop here
  }

  const result = await response.json();   // { days_saved: 7 }
  status.textContent = `Saved ${result.days_saved} days. Click "Show data".`;
});

//show summary button functionality 
type Summary = { days: number; coldest: number; hottest: number; average: number };
const summary_btn = document.querySelector<HTMLButtonElement>("#summary")!;
const summaryText = document.querySelector<HTMLParagraphElement>("#summary_text")!;

summary_btn.addEventListener("click", async () => {
  const response = await fetch("http://localhost:8000/summary");
  const s: Summary = await response.json();

  summaryText.textContent =
    `${s.days} days: coldest ${s.coldest}°C, hottest ${s.hottest}°C, average ${s.average}°C`;
});

//clear page button functionality 
const clear_page_btn = document.querySelector<HTMLButtonElement>("#clear_page")!;

clear_page_btn.addEventListener("click", () => {
  list.innerHTML = "";
  summaryText.textContent = "";
  status.textContent = "";
});