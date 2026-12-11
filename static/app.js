const $ = s => document.querySelector(s);
const config = {
  students: { title: "Students", range: "CGPA", fields: { roll_no: "Roll no", name: "Name", email: "Email", department: "Department", year: "Year", cgpa: "CGPA" } },
  faculty: { title: "Faculty", range: "experience", fields: { emp_id: "Employee ID", name: "Name", email: "Email", department: "Department", designation: "Designation", experience: "Experience" } }
};
let page = 1, sort = "id", order = "asc", editing = null, current = "home", latest = 0;

const el = (tag, text, props = {}) => Object.assign(document.createElement(tag), { textContent: text }, props);

async function api(path, method = "GET", body) {
  const res = await fetch("/api/" + path, { method, headers: { "Content-Type": "application/json" }, body: body && JSON.stringify(body) });
  const data = await res.json();
  if (!res.ok) {
    if (res.status === 401 && path !== "login") show(false);
    throw new Error(data.error);
  }
  return data;
}

function show(signedIn) {
  $("#login").hidden = signedIn;
  $("#app").hidden = !signedIn;
}

async function route() {
  current = config[location.hash.slice(1)] ? location.hash.slice(1) : "home";
  document.querySelectorAll("nav a").forEach(a => a.classList.toggle("active", a.hash === "#" + current));
  $("#home").hidden = current !== "home";
  $("#grid").hidden = current === "home";
  page = 1; sort = "id"; order = "asc";
  ["search", "min", "max"].forEach(id => $("#" + id).value = "");
  if (current === "home") {
    $("#title").textContent = "Home";
    const stats = await api("stats");
    const box = el("div", "", { className: "stats" });
    for (const [key, value] of Object.entries(stats)) {
      const card = el("article", "");
      card.append(el("h3", `${config[key].title}: ${value.total}`));
      Object.entries(value.departments).forEach(([d, n]) => card.append(el("div", `${d}: ${n}`)));
      box.append(card);
    }
    $("#home").replaceChildren(box);
  } else {
    $("#title").textContent = config[current].title;
    $("#min").placeholder = "Min " + config[current].range;
    $("#max").placeholder = "Max " + config[current].range;
    await load();
  }
}

async function load() {
  const request = ++latest, name = current;
  const query = new URLSearchParams({ search: $("#search").value, min: $("#min").value, max: $("#max").value, sort, order, page });
  const data = await api(`${name}?${query}`);
  if (request !== latest || name !== current) return;
  page = data.page;
  const head = el("tr", "");
  for (const [key, label] of Object.entries(config[name].fields)) {
    head.append(el("th", label + (sort === key ? (order === "asc" ? " ▲" : " ▼") : ""), { onclick: () => {
      order = sort === key && order === "asc" ? "desc" : "asc";
      sort = key; page = 1; load();
    } }));
  }
  head.append(el("th", "Actions"));
  $("thead").replaceChildren(head);
  $("tbody").replaceChildren(...data.rows.map(row => {
    const tr = el("tr", "");
    Object.keys(config[name].fields).forEach(key => tr.append(el("td", row[key])));
    const actions = el("td", "");
    actions.append(
      el("button", "Edit", { onclick: () => edit(row) }),
      el("button", "Delete", { onclick: async () => {
        if (confirm(`Delete ${row.name}?`)) { await api(`${name}/${row.id}`, "DELETE"); load(); }
      } })
    );
    tr.append(actions);
    return tr;
  }));
  $("#info").textContent = data.total ? `Page ${data.page} of ${data.pages}, ${data.total} records` : "No matching records";
  $("#prev").disabled = data.page <= 1;
  $("#next").disabled = data.page >= data.pages;
}

function edit(row) {
  editing = row;
  $("#record h3").textContent = row ? "Edit record" : "Add record";
  $("#record .error").textContent = "";
  $("#record div").replaceChildren(...Object.entries(config[current].fields).map(([key, label]) => {
    const wrap = el("label", label);
    wrap.append(el("input", "", { name: key, value: row ? row[key] : "", required: true }));
    return wrap;
  }));
  $("#editor").showModal();
}

$("#login").onsubmit = async e => {
  e.preventDefault();
  try {
    await api("login", "POST", Object.fromEntries(new FormData(e.target)));
    e.target.reset();
    $("#loginError").textContent = "";
    show(true);
    route();
  } catch (error) {
    $("#loginError").textContent = error.message;
  }
};
$("#record").onsubmit = async e => {
  e.preventDefault();
  try {
    await api(editing ? `${current}/${editing.id}` : current, editing ? "PUT" : "POST", Object.fromEntries(new FormData(e.target)));
    $("#editor").close();
    load();
  } catch (error) {
    $("#record .error").textContent = error.message;
  }
};
$("#logout").onclick = async () => { await api("logout", "POST"); show(false); };
$("#add").onclick = () => edit(null);
$("#cancel").onclick = () => $("#editor").close();
$("#prev").onclick = () => { page--; load(); };
$("#next").onclick = () => { page++; load(); };
["search", "min", "max"].forEach(id => $("#" + id).oninput = () => { page = 1; load(); });
window.onhashchange = route;
api("me").then(() => { show(true); route(); }).catch(() => show(false));
