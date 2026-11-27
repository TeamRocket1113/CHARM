import { useRef, useState, type ChangeEvent } from "react";
import { getAvatar, setAvatar } from "../lib/avatar";

const MAX_DIMENSION = 256;

function resizeImage(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        const scale = Math.min(1, MAX_DIMENSION / Math.max(img.width, img.height));
        const canvas = document.createElement("canvas");
        canvas.width = img.width * scale;
        canvas.height = img.height * scale;
        const ctx = canvas.getContext("2d");
        if (!ctx) return reject(new Error("Canvas not supported"));
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        resolve(canvas.toDataURL("image/jpeg", 0.85));
      };
      img.onerror = reject;
      img.src = reader.result as string;
    };
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

export function AvatarUpload() {
  const [preview, setPreview] = useState<string | null>(getAvatar());
  const inputRef = useRef<HTMLInputElement>(null);

  async function handleFile(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const dataUrl = await resizeImage(file);
    setPreview(dataUrl);
    setAvatar(dataUrl);
  }

  return (
    <div className="flex items-center gap-4">
      <div
        onClick={() => inputRef.current?.click()}
        className="glass-panel flex h-20 w-20 cursor-pointer items-center justify-center overflow-hidden rounded-full"
      >
        {preview ? (
          <img src={preview} alt="Profile" className="h-full w-full object-cover" />
        ) : (
          <span className="text-2xl" style={{ color: "var(--text-secondary)" }}>+</span>
        )}
      </div>
      <div>
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          className="rounded-full px-4 py-2 text-sm font-medium"
          style={{ border: "1px solid var(--border-glass)" }}
        >
          {preview ? "Change photo" : "Upload photo"}
        </button>
        {preview && (
          <button
            type="button"
            onClick={() => {
              setPreview(null);
              setAvatar(null);
            }}
            className="ml-2 text-xs underline"
            style={{ color: "var(--text-secondary)" }}
          >
            Remove
          </button>
        )}
        <input ref={inputRef} type="file" accept="image/*" onChange={handleFile} className="hidden" />
      </div>
    </div>
  );
}
