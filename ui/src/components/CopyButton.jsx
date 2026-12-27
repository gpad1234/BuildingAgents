import { useState } from "react";

export default function CopyButton({ text, label = "Copy" }) {
  const [copied, setCopied] = useState(false);

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      // Clipboard API can fail (e.g. insecure context); fail silently.
    }
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  return (
    <button className="copy-btn" onClick={handleCopy} type="button">
      {copied ? "Copied ✓" : label}
    </button>
  );
}
