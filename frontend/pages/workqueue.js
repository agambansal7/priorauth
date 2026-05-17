import { useEffect, useState } from 'react'
import { apiRequest } from '../lib/api'
import FetchState from '../components/FetchState'
import RoleGate from '../components/RoleGate'

export default function Workqueue(){
  const [data,setData]=useState({summary:{},items:[]})
  const [loading,setLoading]=useState(true)
  const [error,setError]=useState('')

  useEffect(()=>{
    apiRequest('/v1/workqueue')
      .then(setData)
      .catch(e=>setError(e.message))
      .finally(()=>setLoading(false))
  },[])

  return <RoleGate allow={['admin','ops','clinician']}><main><h2>Workqueue</h2><FetchState loading={loading} error={error}/><pre>{JSON.stringify(data.summary,null,2)}</pre><ul>{data.items.map((i,idx)=><li key={idx}><a href={`/case?case_id=${i.case_id}`}>{i.case_id}</a> - {i.workflow_status}</li>)}</ul></main></RoleGate>
}
