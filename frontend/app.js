const API = "/api/houses";
const form = document.getElementById("houseForm");
const list = document.getElementById("houseList");
const message = document.getElementById("message");
let houses = [];

const money = value => new Intl.NumberFormat("en-RW", {maximumFractionDigits:0}).format(value);
function showMessage(text, error=false) {
  message.textContent = text;
  message.style.color = error ? "#b4433c" : "#087f78";
  setTimeout(() => { if (message.textContent === text) message.textContent = ""; }, 3500);
}
async function api(url, options={}) {
  const response = await fetch(url, {headers: {"Content-Type":"application/json"}, ...options});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
}
async function loadHouses() {
  try {
    houses = await api(API);
    render();
  } catch (error) {
    list.innerHTML = `<p class="muted">Could not load properties. Check that the backend container is running. (${error.message})</p>`;
  }
}
function render() {
  document.getElementById("totalCount").textContent = houses.length;
  document.getElementById("availableCount").textContent = houses.filter(h => h.status === "Available").length;
  document.getElementById("rentedCount").textContent = houses.filter(h => h.status === "Rented").length;
  const query = document.getElementById("search").value.toLowerCase();
  const filtered = houses.filter(h => `${h.title} ${h.location}`.toLowerCase().includes(query));
  if (!filtered.length) { list.innerHTML = '<p class="muted">No matching properties found.</p>'; return; }
  list.innerHTML = filtered.map(h => `
    <article class="house-card">
      <div class="card-top"><div><h3>${escapeHtml(h.title)}</h3><div class="location">⌖ ${escapeHtml(h.location)}</div></div><span class="status ${h.status}">${h.status}</span></div>
      <div class="details"><span>▦ ${h.bedrooms} bedroom(s)</span><span>Monthly rent</span></div>
      <div class="rent">${money(h.rent)} <small>RWF / month</small></div>
      <p class="description">${escapeHtml(h.description || "No description provided.")}</p>
      <div class="card-actions"><button class="action" onclick="editHouse(${h.id})">Edit</button><button class="action delete" onclick="removeHouse(${h.id})">Delete</button></div>
    </article>`).join("");
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
form.addEventListener("submit", async event => {
  event.preventDefault();
  const id = document.getElementById("houseId").value;
  const payload = {
    title: document.getElementById("title").value.trim(),
    location: document.getElementById("location").value.trim(),
    rent: Number(document.getElementById("rent").value),
    bedrooms: Number(document.getElementById("bedrooms").value),
    status: document.getElementById("status").value,
    description: document.getElementById("description").value.trim()
  };
  try {
    await api(id ? `${API}/${id}` : API, {method: id ? "PUT" : "POST", body: JSON.stringify(payload)});
    resetForm();
    showMessage(id ? "Property updated." : "Property added.");
    await loadHouses();
  } catch (error) { showMessage(error.message, true); }
});
window.editHouse = id => {
  const h = houses.find(item => item.id === id);
  if (!h) return;
  document.getElementById("houseId").value = h.id;
  for (const key of ["title","location","rent","bedrooms","status","description"]) document.getElementById(key).value = h[key];
  document.getElementById("formHeading").textContent = "Update property";
  document.getElementById("submitBtn").textContent = "Update property";
  document.getElementById("cancelBtn").classList.remove("hidden");
  window.scrollTo({top:0, behavior:"smooth"});
};
window.removeHouse = async id => {
  if (!confirm("Delete this property?")) return;
  try { await api(`${API}/${id}`, {method:"DELETE"}); showMessage("Property deleted."); await loadHouses(); }
  catch (error) { showMessage(error.message, true); }
};
function resetForm() {
  form.reset();
  document.getElementById("houseId").value = "";
  document.getElementById("formHeading").textContent = "Add a property";
  document.getElementById("submitBtn").textContent = "Save property";
  document.getElementById("cancelBtn").classList.add("hidden");
}
document.getElementById("cancelBtn").addEventListener("click", resetForm);
document.getElementById("search").addEventListener("input", render);
loadHouses();
