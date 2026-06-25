async function loadDashboard(){
    const response = await fetch("/dashboard");
    const data = await response.json();
    document.getElementById("Dashboard").innerHTML = `
    <p><b>Total Candidates:</b> ${data.total_candidates}</p>
    <p><b>Total Jobs:</b> ${data.total_jobs}</p>
    <p><b>Uploaded Resumes:</b> ${data.resumes_uploaded}</p>
    `;
}

document.getElementById("CandidateForm").addEventListener("submit", async function(e){
    e.preventDefault();
    const formData = new FormData(this);
    const response = await fetch("/candidate", {
        method: "POST",
        body: formData
    });
    const result = await response.json();
    alert(result.message);
    this.reset();
    loaddashboard();
});

document.getElementById("JobForm").addEventListener("submit", async function(e){
    e.preventDefault();
    const formData = new FormData(this);
    const response = await fetch("/job", {
        method: "POST",
        body: formData
    });
    const result = await response.json();
    alert(result.message);
    this.reset();
    loaddashboard();
});

document.getElementById("UploadForm").addEventListener("submit", async function(e){
    e.preventDefault();
    const formData = new FormData(this);
    const response = await fetch("/upload_resume", {
        method: "POST",
        body: formData
    });
    const result = await response.json();
    if (result.skills){
        alert(result.message + "\n\nSkills:\n" + result.skills.join(", "));
    } else {
        alert(result.message);
    }