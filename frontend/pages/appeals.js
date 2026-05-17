import { useState } from 'react'
import { apiRequest } from '../lib/api'
import FetchState from '../components/FetchState'

export default function Appeals(){
  const [out,setOut]=useState(null)
  const [submissionId,setSubmissionId]=useState('')
  const [loading,setLoading]=useState(false)
  const [error,setError]=useState('')
  async function draft(){
    setLoading(true);setError('')
    try { setOut(await apiRequest('/v1/appeals/draft',{method:'POST',body:JSON.stringify({submission_id:submissionId,denial_reason:'missing chart note'})})) }
    catch(e){ setError(e.message) }
    finally{ setLoading(false) }
  }
  return <main><h2>Appeals Draft/Review</h2><input value={submissionId} onChange={e=>setSubmissionId(e.target.value)} placeholder='submission_id'/><button onClick={draft}>Draft Appeal</button><FetchState loading={loading} error={error}/><pre>{JSON.stringify(out,null,2)}</pre></main>
}
