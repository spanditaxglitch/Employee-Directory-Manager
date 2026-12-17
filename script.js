const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const inr = n => new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:2}).format(n);
const inr0 = n => new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n);

let token = '';
try { token = sessionStorage.getItem('tok') || ''; } catch(e) {}
let rows = [], sortKey = 'emp_id', sortDir = 1, editingId = null, deletingId = null;

async function api(path, method='GET', body){
  const r = await fetch(path, {method, headers:{'Content-Type':'application/json','X-Auth-Token':token},
                               body: body ? JSON.stringify(body) : undefined});
  let data = {}; try { data = await r.json(); } catch(e) {}
  if (r.status === 401 && token) { showLogin(); toast('Your session ended. Log in again.', true); throw new Error('session'); }
  if (!r.ok) throw new Error(data.error || 'Something went wrong.');
  return data;
}

let toastTimer;
function toast(msg, bad){
  const t = $('#toast'); t.textContent = msg; t.className = 'show' + (bad ? ' bad' : '');
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.className = '', 3200);
}

/* ---------- login / logout ---------- */
function showLogin(){
  token = ''; try { sessionStorage.removeItem('tok'); } catch(e) {}
  $('#app').hidden = true; $('#login').hidden = false; $('#p').value = '';
}
async function showApp(name){
  if (!name) { name = (await api('/api/me')).username; }
  $('#whoName').textContent = name;
  $('#login').hidden = true; $('#app').hidden = false;
  await load();
}
$('#loginForm').addEventListener('submit', async e => {
  e.preventDefault();
  const err = $('#loginErr'); err.hidden = true;
  const btn = $('#loginBtn'); btn.disabled = true; btn.textContent = 'Checking…';
  try {
    const d = await api('/api/login','POST',{username:$('#u').value.trim(), password:$('#p').value});
    token = d.token; try { sessionStorage.setItem('tok', token); } catch(e) {}
    await showApp(d.username);
    toast(d.created ? `Account created. Welcome, ${d.username}.` : `Welcome back, ${d.username}.`);
  } catch(ex) { err.textContent = ex.message; err.hidden = false; }
  btn.disabled = false; btn.textContent = 'Continue';
});
$('#logoutBtn').addEventListener('click', async () => {
  try { await api('/api/logout','POST'); } catch(e) {}
  showLogin();
});

/* ---------- load + render ---------- */
async function load(){
  try { rows = await api('/api/employees'); render(); }
  catch(e) { if (e.message !== 'session') toast(e.message, true); }
}
function render(){
  const q = $('#q').value.trim().toLowerCase(), dep = $('#deptFilter').value;
  const depts = [...new Set(rows.map(r => r.department))].sort();
  const sel = $('#deptFilter'); const keep = sel.value;
  sel.innerHTML = '<option value="">All departments</option>' + depts.map(d => `<option>${esc(d)}</option>`).join('');
  sel.value = depts.includes(keep) ? keep : '';
  $('#deptList').innerHTML = depts.map(d => `<option value="${esc(d)}">`).join('');

  // stats are for the whole directory
  const total = rows.reduce((a, r) => a + r.salary, 0);
  $('#sCount').textContent = rows.length;
  $('#sPay').textContent = inr0(total);
  $('#sAvg').textContent = rows.length ? inr0(total / rows.length) : inr0(0);

  let view = rows.filter(r => (!sel.value || r.department === sel.value) &&
      (!q || String(r.emp_id).includes(q) || r.name.toLowerCase().includes(q) || r.department.toLowerCase().includes(q)));
  view.sort((a, b) => (a[sortKey] > b[sortKey] ? 1 : a[sortKey] < b[sortKey] ? -1 : 0) * sortDir);

  $('#rows').innerHTML = view.map(r => `
    <tr>
      <td class="id">${r.emp_id}</td><td>${esc(r.name)}</td><td>${esc(r.department)}</td>
      <td class="num">${inr(r.salary)}</td><td>${esc(r.joining_date)}</td>
      <td class="actions">
        <button class="btn small" data-edit="${r.emp_id}">Edit</button>
        <button class="btn small" data-del="${r.emp_id}">Delete</button>
      </td>
    </tr>`).join('');

  const empty = $('#empty');
  empty.hidden = view.length > 0;
  if (!view.length) empty.textContent = rows.length ? 'No employees match your search. Clear the search or filter to see everyone.'
                                                    : 'The directory is empty. Select “Add employee” to create the first record.';
  $('#count').textContent = view.length ? `Showing ${view.length} of ${rows.length} employees` : '';

  document.querySelectorAll('th[data-k]').forEach(th => {
    const on = th.dataset.k === sortKey;
    on ? th.setAttribute('aria-sort', sortDir === 1 ? 'ascending' : 'descending') : th.removeAttribute('aria-sort');
    th.querySelector('.arrow').textContent = on ? (sortDir === 1 ? '▲' : '▼') : '';
  });
}
document.querySelectorAll('th[data-k]').forEach(th => th.addEventListener('click', () => {
  sortDir = (sortKey === th.dataset.k) ? -sortDir : 1; sortKey = th.dataset.k; render();
}));
$('#q').addEventListener('input', render);
$('#deptFilter').addEventListener('change', render);

/* ---------- add / edit ---------- */
function openForm(emp){
  editingId = emp ? emp.emp_id : null;
  $('#dlgTitle').textContent = emp ? 'Edit employee' : 'Add employee';
  $('#formErr').hidden = true;
  $('#fId').value = emp ? emp.emp_id : '';
  $('#fName').value = emp ? emp.name : '';
  $('#fDept').value = emp ? emp.department : '';
  $('#fSalary').value = emp ? emp.salary : '';
  $('#fDate').value = emp ? emp.joining_date : '';
  $('#fId').disabled = $('#fDate').disabled = !!emp;     // ID + joining date are locked when editing
  $('#dateHint').hidden = !emp;
  $('#empDlg').showModal();
  (emp ? $('#fName') : $('#fId')).focus();
}
$('#addBtn').addEventListener('click', () => openForm(null));
$('#cancelBtn').addEventListener('click', () => $('#empDlg').close());
$('#rows').addEventListener('click', e => {
  const ed = e.target.closest('[data-edit]'), del = e.target.closest('[data-del]');
  if (ed) openForm(rows.find(r => r.emp_id == ed.dataset.edit));
  if (del) {
    const emp = rows.find(r => r.emp_id == del.dataset.del); deletingId = emp.emp_id;
    $('#delText').textContent = `This permanently removes ${emp.name} (ID ${emp.emp_id}) from the database.`;
    $('#delDlg').showModal();
  }
});
$('#empForm').addEventListener('submit', async e => {
  e.preventDefault();
  const fe = $('#formErr'); fe.hidden = true;
  const btn = $('#saveBtn'); btn.disabled = true;
  try {
    if (editingId === null) {
      await api('/api/employees','POST',{emp_id:$('#fId').value, name:$('#fName').value, department:$('#fDept').value,
                                         salary:$('#fSalary').value, joining_date:$('#fDate').value});
      toast('Employee added.');
    } else {
      await api('/api/employees/' + editingId,'PUT',{name:$('#fName').value, department:$('#fDept').value, salary:$('#fSalary').value});
      toast('Employee updated.');
    }
    $('#empDlg').close(); await load();
  } catch(ex) { if (ex.message !== 'session') { fe.textContent = ex.message; fe.hidden = false; } }
  btn.disabled = false;
});

/* ---------- delete ---------- */
$('#delCancel').addEventListener('click', () => $('#delDlg').close());
$('#delForm').addEventListener('submit', async e => {
  e.preventDefault();
  try { await api('/api/employees/' + deletingId, 'DELETE'); toast('Employee deleted.'); await load(); }
  catch(ex) { if (ex.message !== 'session') toast(ex.message, true); }
  $('#delDlg').close();
});

/* ---------- start ---------- */
if (token) { showApp().catch(() => {}); }
