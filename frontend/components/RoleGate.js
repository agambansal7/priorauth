import { getClientRole } from '../lib/api'

export default function RoleGate({allow, children}) {
  const role = getClientRole()
  if (!allow.includes(role)) return <p style={{color:'crimson'}}>Access denied for role: {role}</p>
  return children
}
