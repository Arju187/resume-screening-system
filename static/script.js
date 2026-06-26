const BASE_URL = "http://127.0.0.1:8000";
async function loadDashboard() {
    const response = await fetch(`${BASE_URL}/dashboard`);
    const data = await response.json();
    document.getElementById("dashboard").innerHTML = `
        <p><b>Total Candidates:</b> ${data.total_candidates}</p>
        <p><b>Total Jobs:</b> ${data.total_jobs}</p>
        <p><b>Uploaded Resumes:</b> ${data.uploaded_resumes}</p>
        <p><b>Parsed Resumes:</b> ${data.parsed_resumes}</p>
    `;
}
document.getElementById("candidateForm").addEventListener("submit", async function(e){
    e.preventDefault();
    const formData = new FormData(this);
    const response = await fetch(`${BASE_URL}/candidate`,{
        method:"POST",
        body:formData
    });
    const data = await response.json();
    alert(data.message);
    this.reset();
    loadCandidates();
    loadDashboard();
});
document.getElementById("jobForm").addEventListener("submit",async function(e){
    e.preventDefault();
    const formData = new FormData(this);
    const response = await fetch(`${BASE_URL}/job`,{
        method:"POST",
        body:formData
    });
    const data = await response.json();
    alert(data.message);
    this.reset();
    loadJobs();
    loadDashboard();
});
document.getElementById("uploadForm").addEventListener("submit",async function(e){
    e.preventDefault();
    const formData = new FormData(this);
    const response = await fetch(`${BASE_URL}/upload`,{
        method:"POST",
        body:formData
    });
    const data = await response.json();
    document.getElementById("uploadResult").innerHTML=`
        <h3>Resume Analysis</h3>
        <p><b>Email :</b> ${data.email}</p>
        <p><b>Phone :</b> ${data.phone}</p>
        <p><b>Experience :</b> ${data.experience}</p>
        <p><b>Skills :</b> ${data.skills.join(", ")}</p>
    `;
    this.reset();
    loadDashboard();
});
async function loadCandidates(){
    const response = await fetch(`${BASE_URL}/candidates`);
    const data = await response.json();
    let html = `
    <table>
    <tr>
    <th>ID</th>
    <th>Name</th>
    <th>Email</th>
    <th>Experience</th>
    </tr>
    `;
    data.forEach(candidate=>{
        html+=`
        <tr>
        <td>${candidate.id}</td>
        <td>${candidate.name}</td>
        <td>${candidate.email}</td>
        <td>${candidate.experience}</td>
        </tr>
        `;
    });
    html+="</table>";
    document.getElementById("candidateList").innerHTML=html;
}
async function loadJobs(){
    const response=await fetch(`${BASE_URL}/jobs`);
    const data=await response.json();
    let html=`
    <table>
    <tr>
    <th>ID</th>
    <th>Job</th>
    <th>Company</th>
    </tr>
    `;
    data.forEach(job=>{
        html+=`
        <tr>
        <td>${job.id}</td>
        <td>${job.job_title}</td>
        <td>${job.company}</td>
        </tr>
        `;
    });
    html+="</table>";
    document.getElementById("jobList").innerHTML=html;
}
async function searchSkill(){
    const skill=document.getElementById("skill").value;
    const response=await fetch(`${BASE_URL}/search/${skill}`);
    const data=await response.json();
    let html="";
    if(data.length===0){
        html="<h3>No Candidate Found</h3>";
    }
    else{
        data.forEach(candidate=>{
            html+=`
            <div class="result">
            <h3>${candidate.name}</h3>
            <p>${candidate.email}</p>
            <p>${candidate.skills.join(", ")}</p>
            </div>
            `;
        });
    }
    document.getElementById("searchResult").innerHTML=html;
}
async function recommendJob(){
    const id=document.getElementById("recommendId").value;
    const response=await fetch(`${BASE_URL}/recommend/${id}`);
    const data=await response.json();
    let html="";
    data.forEach(job=>{
        html+=`
        <div class="result">
        <h3>${job.job_title}</h3>
        <p><b>Company :</b> ${job.company}</p>
        <p><b>Score :</b> ${job.match_score}%</p>
        <p><b>Priority :</b> ${job.priority}</p>
        <p><b>Matched Skills :</b> ${job.matched_skills.join(", ")}</p>
        <p><b>Missing Skills :</b> ${job.missing_skills.join(", ")}</p>
        </div>
        <hr>
        `;
    });
    document.getElementById("recommendation").innerHTML=html;
}
loadDashboard();
loadCandidates();
loadJobs();