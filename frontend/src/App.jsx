import { useState } from "react";

function Badge({ text, type }) {
  const styles = {
    success: "bg-green-100 text-green-700",
    danger: "bg-red-100 text-red-700",
    info: "bg-blue-100 text-blue-700",
  };

  return (
    <span className={`px-3 py-1 rounded-full text-sm font-semibold ${styles[type]}`}>
      {text}
    </span>
  );
}

export default function App() {
  const [jdText, setJdText] = useState("");
  const [resume, setResume] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!jdText || !resume) {
      alert("Please paste JD and upload resume");
      return;
    }

    const formData = new FormData();
    formData.append("jd_text", jdText);
    formData.append("resume_file", resume);

    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/qualification-check", {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      setResult(data);
    } catch {
      alert("Backend connection failed");
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-gray-100">
      {/* NAVBAR */}
      <nav className="bg-white shadow-md px-6 py-4 flex justify-between items-center">
        <h1 className="text-xl font-bold text-blue-600">ATS Checker</h1>
        <ul className="flex gap-6 text-gray-600 font-medium">
          <li className="hover:text-blue-600 cursor-pointer">Home</li>
          <li className="hover:text-blue-600 cursor-pointer">How it Works</li>
          <li className="hover:text-blue-600 cursor-pointer">About</li>
        </ul>
      </nav>

      {/* MAIN CONTENT */}
      <div className="max-w-5xl mx-auto p-6">
        <div className="bg-white rounded-2xl shadow-lg p-6">
          <h2 className="text-2xl font-bold text-center mb-2">
            Resume Eligibility & Skill Match
          </h2>
          <p className="text-center text-gray-500 mb-6">
            Check your eligibility before applying to any job
          </p>

          {/* FORM */}
          <form onSubmit={handleSubmit} className="grid md:grid-cols-2 gap-4">
            <textarea
              rows={8}
              placeholder="Paste Job Description here..."
              className="border rounded-xl p-4 focus:ring-2 focus:ring-blue-400 outline-none"
              value={jdText}
              onChange={(e) => setJdText(e.target.value)}
            />

            <div className="flex flex-col justify-between">
              <input
                type="file"
                accept="application/pdf"
                onChange={(e) => setResume(e.target.files[0])}
                className="border rounded-xl p-3"
              />

              <button
                type="submit"
                className="mt-4 bg-blue-600 text-white py-3 rounded-xl font-semibold hover:bg-blue-700 transition"
              >
                {loading ? "Analyzing..." : "Check Now"}
              </button>
            </div>
          </form>

          {/* RESULT */}
          {result && (
            <div className="mt-8 space-y-6">
              {/* EDUCATION */}
              <div className="border rounded-xl p-4">
                <h3 className="text-lg font-semibold mb-2">🎓 Education</h3>
                <p><strong>JD:</strong> {result.JD_Qualification}</p>
                <p><strong>You:</strong> {result.Your_Qualification}</p>
                <div className="mt-2">
                  <Badge
                    text={result.Education_Status}
                    type={result.Education_Status === "ELIGIBLE" ? "success" : "danger"}
                  />
                </div>
              </div>

              {/* PASSOUT */}
              <div className="border rounded-xl p-4">
                <h3 className="text-lg font-semibold mb-2">📅 Passout Year</h3>
                <p><strong>JD Year:</strong> {result.JD_Passout_Year}</p>
                <p><strong>Your Year:</strong> {result.Your_Passout_Year}</p>
                <div className="mt-2">
                  <Badge
                    text={result.Eligibility}
                    type={result.Eligibility === "ELIGIBLE" ? "success" : "danger"}
                  />
                </div>
              </div>

              {/* SKILLS */}
              <div className="border rounded-xl p-4">
                <h3 className="text-lg font-semibold mb-2">🧠 Skill Match</h3>
                <p className="mb-3 text-blue-600 font-semibold">
                  Match Score: {result.Skill_Matching_Score}%
                </p>

                <div className="mb-3">
                  <strong>Matched Skills</strong>
                  <div className="flex flex-wrap gap-2 mt-2">
                    {result.Matched_Skills.length ? (
                      result.Matched_Skills.map((s, i) => (
                        <span key={i} className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-sm">
                          {s}
                        </span>
                      ))
                    ) : (
                      <span className="text-gray-400 text-sm">None</span>
                    )}
                  </div>
                </div>

                <div>
                  <strong>Missing Skills</strong>
                  <div className="flex flex-wrap gap-2 mt-2">
                    {result.Missing_Skills.length ? (
                      result.Missing_Skills.map((s, i) => (
                        <span key={i} className="bg-red-100 text-red-700 px-3 py-1 rounded-full text-sm">
                          {s}
                        </span>
                      ))
                    ) : (
                      <span className="text-green-600 text-sm">No missing skills 🎉</span>
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* FOOTER */}
      <footer className="text-center text-gray-400 text-sm py-6">
        © 2025 ATS Resume Checker | Built with FastAPI & React | 
        Developer:Praveen KS | <a href="https://www.linkedin.com/in/praveen-ks-284ba3245/" >LinkeDin</a> | <a href="https://github.com/PraveenKS32/" >GitHub</a>
        
      </footer>
    </div>
  );
}
