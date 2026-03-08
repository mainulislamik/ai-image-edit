import { useState } from "react"

export default function Home() {
  const [instruction, setInstruction] = useState("")
  const [file, setFile] = useState(null)
  const [outputUrl, setOutputUrl] = useState("")
  const [loading, setLoading] = useState(false)
  const apiBase = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000"
  const onSubmit = async (e) => {
    e.preventDefault()
    if (!file || !instruction) return
    setLoading(true)
    const fd = new FormData()
    fd.append("raw_image", file)
    fd.append("instruction", instruction)
    try {
      const res = await fetch(`${apiBase}/api/infer`, {
        method: "POST",
        body: fd,
      })
      const data = await res.json()
      setOutputUrl(data.output_url || "")
    } catch (err) {
      setOutputUrl("")
    }
    setLoading(false)
  }
  return (
    <div style={{ maxWidth: 640, margin: "40px auto", fontFamily: "sans-serif" }}>
      <h1>AI Photo Editor</h1>
      <form onSubmit={onSubmit}>
        <div style={{ marginBottom: 12 }}>
          <input type="file" accept="image/*" onChange={(e) => setFile(e.target.files?.[0] || null)} />
        </div>
        <div style={{ marginBottom: 12 }}>
          <input
            type="text"
            placeholder="Enter instruction (e.g., increase brightness)"
            value={instruction}
            onChange={(e) => setInstruction(e.target.value)}
            style={{ width: "100%", padding: 8 }}
          />
        </div>
        <button type="submit" disabled={loading}>{loading ? "Processing..." : "Edit Image"}</button>
      </form>
      {outputUrl && (
        <div style={{ marginTop: 24 }}>
          <h3>Result</h3>
          <img src={outputUrl} alt="Edited" style={{ maxWidth: "100%" }} />
          <div style={{ marginTop: 8 }}>
            <a href={outputUrl} download>Download</a>
          </div>
        </div>
      )}
    </div>
  )
}
