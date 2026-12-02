"use client";
import { useState } from "react";
const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";
type Result = { id:string; source_filename:string; process: {process_name:string;confidence_score:number;steps:{step_id:string;action:string;role:string;dependencies:string[]}[]};review_status:string };
export default function Home(){
 const [file,setFile]=useState<File|null>(null); const [result,setResult]=useState<Result|null>(null); const [error,setError]=useState(""); const [busy,setBusy]=useState(false);
 async function submit(){ if(!file)return;setBusy(true);setError("");setResult(null);const form=new FormData();form.append("file",file);
  try{const res=await fetch(`${API}/extract_process`,{method:"POST",body:form});const body=await res.json();if(!res.ok)throw new Error(body.detail||"Extraction failed");setResult(body);}catch(e){setError(e instanceof Error?e.message:"Unexpected error");}finally{setBusy(false);}}
 async function review(status:"approved"|"rejected"){if(!result)return;const res=await fetch(`${API}/processes/${result.id}/review`,{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({review_status:status})});const body=await res.json();if(res.ok)setResult(body);else setError(body.detail||"Could not update review status");}
 return <main className="shell"><p className="muted">INTERNAL WORKFLOW AUTOMATION</p><h1>SOP Workflow Reviewer</h1><p className="muted">Upload an SOP, extract structured steps, and review the generated process model.</p>
  <section className="panel"><h2>Upload SOP document</h2><p className="muted">Accepted formats: PDF and TXT. Maximum size is configured by the API.</p><div className="row"><input type="file" accept=".pdf,.txt" onChange={e=>setFile(e.target.files?.[0]||null)}/><button className="button" disabled={!file||busy} onClick={submit}>{busy?"Processing...":"Extract workflow"}</button></div>{error&&<p className="error">{error}</p>}</section>
  {result&&<section className="panel"><div className="row"><h2>{result.process.process_name}</h2><span className="muted">Status: {result.review_status}</span></div><p className="muted">Source: {result.source_filename} · Confidence indicator: {(result.process.confidence_score*100).toFixed(0)}%</p>
   {result.process.steps.map(s=><article key={s.step_id}><h3>{s.step_id}: {s.action}</h3><p className="muted">Role: {s.role} · Depends on: {s.dependencies.join(", ")||"None"}</p></article>)}
   <div className="row"><button className="button" onClick={()=>review("approved")}>Approve</button><button className="button" style={{background:"#b42318"}} onClick={()=>review("rejected")}>Reject</button></div><h3>Structured JSON</h3><pre>{JSON.stringify(result.process,null,2)}</pre>
  </section>}
 </main>;
}
