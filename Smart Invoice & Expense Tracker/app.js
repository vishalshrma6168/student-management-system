const defaults = {
  invoices: [
    {id:"INV-2024",name:"Nova Technologies",date:"2024-12-24",amount:48000,status:"Paid"},
    {id:"INV-2023",name:"Bright Digital",date:"2024-12-22",amount:32500,status:"Pending"},
    {id:"INV-2022",name:"Urban Spaces",date:"2024-12-18",amount:76000,status:"Paid"},
    {id:"INV-2021",name:"Green Foods Co.",date:"2024-12-14",amount:18500,status:"Overdue"}
  ],
  expenses: [
    {name:"Figma & Adobe",category:"Software",date:"2024-12-23",amount:18500,payment:"Card"},
    {name:"Office Supplies",category:"Office",date:"2024-12-20",amount:9200,payment:"Cash"},
    {name:"Google Ads",category:"Marketing",date:"2024-12-18",amount:26700,payment:"Bank"},
    {name:"Team Travel",category:"Travel",date:"2024-12-15",amount:14800,payment:"Card"},
    {name:"Internet & Utilities",category:"Utilities",date:"2024-12-12",amount:6600,payment:"Bank"}
  ]
};

let data = JSON.parse(localStorage.getItem("finovaData")) || structuredClone(defaults);
const rupees = n => "₹" + Number(n).toLocaleString("en-IN");
const compactRupees = n => n >= 100000 ? "₹" + (n/100000).toFixed(2).replace(/\.?0+$/, "") + "L" : rupees(n);

function save(){ localStorage.setItem("finovaData",JSON.stringify(data)); }
function toast(message){const el=document.getElementById("toast");el.textContent=message;el.classList.add("show");setTimeout(()=>el.classList.remove("show"),2200);}

function updateTotals(){
  const income = data.invoices.filter(i=>i.status==="Paid").reduce((sum,i)=>sum+i.amount,0);
  const expense = data.expenses.reduce((sum,i)=>sum+i.amount,0);
  const displayIncome = income || 384200;
  const displayExpense = expense || 135700;
  const profit = displayIncome - displayExpense;
  document.getElementById("totalIncome").textContent=rupees(displayIncome);
  document.getElementById("totalExpenses").textContent=rupees(displayExpense);
  document.getElementById("totalBalance").textContent=rupees(profit);
  document.getElementById("monthlyProfit").textContent=rupees(profit);
  document.getElementById("expenseTotal").textContent=compactRupees(displayExpense);
  document.getElementById("profitRevenue").textContent=rupees(displayIncome);
  document.getElementById("profitExpense").textContent=rupees(displayExpense);
  document.getElementById("reportRevenue").textContent=rupees(displayIncome);
  document.getElementById("reportExpenses").textContent=rupees(displayExpense);
  document.getElementById("reportProfit").textContent=rupees(profit);
  document.getElementById("profitBar").style.width=Math.max(5,(profit/displayIncome*100)||0)+"%";
}

function renderInvoices(){
  const recent=document.getElementById("recentInvoices");
  recent.innerHTML=data.invoices.slice(0,4).map(i=>`
    <div class="invoice-row"><div class="invoice-icon"><svg viewBox="0 0 24 24"><path d="M7 3h8l3 3v15H7V3Zm8 0v4h3M10 12h5M10 16h5"/></svg></div><div class="invoice-info"><strong>${i.name}</strong><span>${i.id} · ${formatDate(i.date)}</span></div><div class="invoice-amount"><strong>${rupees(i.amount)}</strong><span class="status ${i.status.toLowerCase()}">${i.status}</span></div></div>`).join("");
  document.getElementById("invoiceTable").innerHTML=data.invoices.map(i=>`
    <tr><td><div class="table-name"><div class="table-avatar">${i.id.slice(-3)}</div><strong>${i.id}</strong></div></td><td>${i.name}</td><td>${formatDate(i.date)}</td><td><strong>${rupees(i.amount)}</strong></td><td><span class="status ${i.status.toLowerCase()}">${i.status}</span></td><td><button class="row-actions" onclick="deleteInvoice('${i.id}')">•••</button></td></tr>`).join("");
  document.getElementById("invoiceCount").textContent=`${data.invoices.length} invoices in your workspace`;
}

function renderExpenses(){
  document.getElementById("expenseTable").innerHTML=data.expenses.map((e,i)=>`
    <tr><td><div class="table-name"><div class="table-avatar">${e.name.slice(0,2).toUpperCase()}</div><strong>${e.name}</strong></div></td><td>${e.category}</td><td>${formatDate(e.date)}</td><td><strong>${rupees(e.amount)}</strong></td><td>${e.payment}</td><td><button class="row-actions" onclick="deleteExpense(${i})">•••</button></td></tr>`).join("");
  document.getElementById("expenseCount").textContent=`${data.expenses.length} expenses recorded`;
  renderSpending();
}

function renderSpending(){
  const categories=["Software","Marketing","Office","Travel","Utilities"];
  const colors=["#91b866","#d9ae69","#7faaa1","#d58d69","#a6aca5"];
  const amounts=categories.map(cat=>data.expenses.filter(e=>e.category===cat).reduce((s,e)=>s+e.amount,0));
  const total=amounts.reduce((a,b)=>a+b,0)||135700;
  document.getElementById("spendingList").innerHTML=categories.slice(0,4).map((cat,i)=>{
    const pct=Math.round((amounts[i]/total)*100)||[42,26,18,14][i];
    return `<div class="spending-item"><i style="background:${colors[i]}"></i><span>${cat}</span><strong>${pct}%</strong></div>`;
  }).join("");
  let start=0;const segments=amounts.map((amount,i)=>{const pct=total?amount/total*100:0;const seg=`${colors[i]} ${start}% ${start+pct}%`;start+=pct;return seg;}).join(",");
  document.getElementById("donutChart").style.background=`conic-gradient(${segments||"#91b866 0 42%,#d9ae69 42% 68%,#7faaa1 68% 84%,#d58d69 84% 100%"})`;
}

function formatDate(date){
  if(!date)return "";
  return new Date(date+"T00:00:00").toLocaleDateString("en-IN",{day:"2-digit",month:"short",year:"numeric"});
}

function showView(view){
  document.querySelectorAll(".view-section").forEach(el=>el.hidden=true);
  document.getElementById("dashboardView").hidden=view!=="dashboard";
  if(view!=="dashboard")document.getElementById(view+"View").hidden=false;
  document.querySelectorAll(".nav-item").forEach(b=>b.classList.toggle("active",b.dataset.view===view));
  const titles={dashboard:"Good morning, Arjun",invoices:"Invoices",expenses:"Expenses",reports:"Financial reports",settings:"Settings"};
  document.getElementById("pageTitle").textContent=titles[view];
  document.getElementById("sidebar").classList.remove("open");
}

function openModal(type){
  document.getElementById("modalBackdrop").hidden=false;
  document.getElementById("entryType").value=type;
  document.getElementById("modalEyebrow").textContent=type==="invoice"?"New invoice":"New expense";
  document.getElementById("modalTitle").textContent=type==="invoice"?"Create invoice":"Add expense";
  document.getElementById("nameLabel").childNodes[0].textContent=type==="invoice"?"Client name":"Expense name";
  document.getElementById("entryName").placeholder=type==="invoice"?"Enter client name":"Enter expense name";
  document.getElementById("categoryLabel").hidden=type==="invoice";
  document.getElementById("statusLabel").hidden=type==="expense";
  document.getElementById("entryDate").value=new Date().toISOString().slice(0,10);
}
function closeModal(){document.getElementById("modalBackdrop").hidden=true;document.getElementById("entryForm").reset();}

document.querySelectorAll(".nav-item").forEach(b=>b.addEventListener("click",()=>showView(b.dataset.view)));
document.querySelectorAll("[data-view-link]").forEach(b=>b.addEventListener("click",()=>showView(b.dataset.viewLink)));
document.getElementById("menuButton").addEventListener("click",()=>document.getElementById("sidebar").classList.toggle("open"));
document.getElementById("newEntryButton").addEventListener("click",()=>openModal("invoice"));
document.getElementById("createInvoiceButton").addEventListener("click",()=>openModal("invoice"));
document.getElementById("addExpenseButton").addEventListener("click",()=>openModal("expense"));
document.getElementById("closeModal").addEventListener("click",closeModal);
document.getElementById("cancelModal").addEventListener("click",closeModal);
document.getElementById("modalBackdrop").addEventListener("click",e=>{if(e.target.id==="modalBackdrop")closeModal();});

document.getElementById("entryForm").addEventListener("submit",e=>{
  e.preventDefault();
  const type=document.getElementById("entryType").value;
  const name=document.getElementById("entryName").value.trim();
  const amount=Number(document.getElementById("entryAmount").value);
  const date=document.getElementById("entryDate").value;
  if(type==="invoice"){
    const id="INV-"+(2025+data.invoices.length);
    data.invoices.unshift({id,name,date,amount,status:document.getElementById("entryStatus").value});
  }else{
    data.expenses.unshift({name,category:document.getElementById("entryCategory").value,date,amount,payment:"Card"});
  }
  save();renderAll();closeModal();toast(type==="invoice"?"Invoice created":"Expense added");
});

window.deleteInvoice=id=>{if(confirm("Delete this invoice?")){data.invoices=data.invoices.filter(i=>i.id!==id);save();renderAll();toast("Invoice deleted");}};
window.deleteExpense=i=>{if(confirm("Delete this expense?")){data.expenses.splice(i,1);save();renderAll();toast("Expense deleted");}};

document.getElementById("saveSettings").addEventListener("click",()=>toast("Business profile saved"));
document.getElementById("exportData").addEventListener("click",()=>{
  const blob=new Blob([JSON.stringify(data,null,2)],{type:"application/json"});
  const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="finova-data.json";a.click();URL.revokeObjectURL(a.href);
});
document.getElementById("clearData").addEventListener("click",()=>{
  if(confirm("Clear all invoice and expense records?")){
    data={invoices:[],expenses:[]};save();renderAll();toast("All records cleared");
  }
});
document.getElementById("downloadReportButton").addEventListener("click",()=>window.print());
document.getElementById("searchButton").addEventListener("click",()=>{showView("invoices");document.getElementById("invoiceCount").focus();});

function renderLineChart(){
  const values=[42,48,57,52,68,78];
  document.getElementById("lineChart").innerHTML=values.map((v,i)=>`<div class="line-bar" style="height:${v}%"><span>${["Jul","Aug","Sep","Oct","Nov","Dec"][i]}</span></div>`).join("");
}
function renderAll(){updateTotals();renderInvoices();renderExpenses();renderLineChart();}

const hour=new Date().getHours();
document.getElementById("todayLabel").textContent=new Date().toLocaleDateString("en-IN",{weekday:"long",day:"2-digit",month:"long"});
if(hour<12)document.getElementById("pageTitle").textContent="Good morning, Arjun";
else if(hour<18)document.getElementById("pageTitle").textContent="Good afternoon, Arjun";
else document.getElementById("pageTitle").textContent="Good evening, Arjun";
renderAll();
