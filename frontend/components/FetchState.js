export default function FetchState({loading, error}) {
  if (loading) return <p>Loading...</p>
  if (error) return <p style={{color:'crimson'}}>Error: {error}</p>
  return null
}
