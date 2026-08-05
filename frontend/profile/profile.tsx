import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowLeft, FolderOpen, Upload } from "lucide-react";

interface User {
  id: number;
  fullname: string;
  email: string;
  profile_image?: string;
}

const DEFAULT_AVATAR = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><circle cx='50' cy='50' r='50' fill='%23E2E8F0'/><circle cx='50' cy='38' r='18' fill='%2394A3B8'/><path d='M20 85C20 66 33 60 50 60C67 60 80 85 80 85' fill='%2394A3B8'/></svg>";

export const Profile = () => {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const storedUser: User = JSON.parse(localStorage.getItem("user") || "{}");

  const [user, setUser] = useState<User>(storedUser);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleUpload = async () => {
    if (!selectedFile) {
      alert("Please select an image first.");
      return;
    }

    try {
      const formData = new FormData();
      formData.append("image", selectedFile);

      const res = await fetch("/api/auth/profile/image", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${localStorage.getItem("token")}`,
        },
        body: formData,
      });

      if (!res.ok) {
        const error = await res.json();
        alert(error.detail || "Upload failed");
        return;
      }

      const data = await res.json();

      const updatedUser: User = {
        ...user,
        profile_image: data.profile_image,
      };

      localStorage.setItem("user", JSON.stringify(updatedUser));
      setUser(updatedUser);

      alert("Profile image updated successfully!");
    } catch (error) {
      console.error(error);
      alert("Something went wrong.");
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 flex justify-center items-center p-6 relative">
      <div className="w-full max-w-md bg-white rounded-2xl shadow-lg p-8 relative">
        {/* Back Button */}
        <button
          onClick={() => navigate(-1)}
          className="flex items-center gap-1 text-sm text-gray-600 hover:text-black mb-4 transition font-medium cursor-pointer"
        >
          <ArrowLeft className="w-4 h-4" /> Back
        </button>

        <h2 className="text-2xl font-bold text-center mb-6 text-gray-900">
          My Profile
        </h2>

        <div className="flex justify-center mb-6">
          <img
            src={
              selectedFile
                ? URL.createObjectURL(selectedFile)
                : user.profile_image
                ? `http://localhost:8000${user.profile_image}`
                : DEFAULT_AVATAR
            }
            alt="Profile"
            className="w-32 h-32 rounded-full object-cover border-4 border-gray-200 shadow-sm bg-gray-50"
          />
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-semibold mb-1 text-gray-700">
              Full Name
            </label>
            <input
              value={user.fullname || ""}
              readOnly
              className="w-full border border-gray-300 rounded-lg px-4 py-2 bg-gray-50 text-gray-800"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold mb-1 text-gray-700">
              Email
            </label>
            <input
              value={user.email || ""}
              readOnly
              className="w-full border border-gray-300 rounded-lg px-4 py-2 bg-gray-50 text-gray-800"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold mb-2 text-gray-700">
              Change Profile Picture
            </label>

            {/* Hidden File Input */}
            <input
              type="file"
              accept="image/*"
              ref={fileInputRef}
              onChange={(e) => {
                if (e.target.files && e.target.files.length > 0) {
                  setSelectedFile(e.target.files[0]);
                }
              }}
              className="hidden"
            />

            {/* Custom Browse Files Button & Status */}
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="flex items-center gap-2 bg-gray-200 hover:bg-gray-300 text-gray-800 text-sm font-medium px-4 py-2 rounded-lg transition cursor-pointer shadow-sm border border-gray-300"
              >
                <FolderOpen className="w-4 h-4 text-gray-600" />
                Browse Files
              </button>
              <span className="text-xs text-gray-500 truncate max-w-[180px]">
                {selectedFile ? selectedFile.name : "No file chosen"}
              </span>
            </div>
          </div>

          <button
            onClick={handleUpload}
            className="w-full flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 text-white font-medium py-2.5 rounded-lg transition shadow-sm cursor-pointer mt-2"
          >
            <Upload className="w-4 h-4" />
            Upload Profile Picture
          </button>
        </div>
      </div>
    </div>
  );
};