const API_BASE = "/api";

function saveTokens(tokens){ localStorage.setItem("access", tokens.access); localStorage.setItem("refresh", tokens.refresh || ""); }
function getAccess(){ return localStorage.getItem("access"); }
function logout(){ localStorage.removeItem("access"); localStorage.removeItem("refresh"); }

async function authFetch(url, options={}){
  const headers = options.headers || {};
  const token = getAccess();
  if(token) headers["Authorization"] = `Bearer ${token}`;
  headers["Content-Type"] = headers["Content-Type"] || "application/json";
  const opts = { ...options, headers };
  let res = await fetch(url, opts);
  if(res.status === 401 && localStorage.getItem("refresh")){
    const rr = await fetch(`${API_BASE}/token/refresh/`, { method:"POST", headers:{ "Content-Type":"application/json" }, body: JSON.stringify({ refresh: localStorage.getItem("refresh") }) });
    if(rr.ok){
      const data = await rr.json();
      saveTokens({ access: data.access, refresh: localStorage.getItem("refresh") });
      opts.headers["Authorization"] = `Bearer ${data.access}`;
      res = await fetch(url, opts);
    }
  }
  return res;
}

async function login(username, password){
  const res = await fetch(`${API_BASE}/token/`, { method:"POST", headers:{ "Content-Type":"application/json" }, body: JSON.stringify({ username, password }) });
  if(!res.ok) throw new Error("Invalid credentials");
  const tokens = await res.json(); saveTokens(tokens); return tokens;
}
