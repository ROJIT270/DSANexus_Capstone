import { useState } from "react";

interface User {
  id: number;
  fullname: string;
  email: string;
  profile_image?: string;
}

export const Profile = () => {
  const storedUser: User = JSON.parse(localStorage.getItem("user") || "{}");

  const [user, setUser] = useState<User>(storedUser);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleUpload = async () => {
    if (!selectedFile) {
      alert("Please select an image.");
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
    <div className="min-h-screen bg-gray-100 flex justify-center items-center p-6">
      <div className="w-full max-w-md bg-white rounded-2xl shadow-lg p-8">

        <h2 className="text-2xl font-bold text-center mb-6">
          My Profile
        </h2>

        <div className="flex justify-center mb-6">
          <img
            src={
              selectedFile
                ? URL.createObjectURL(selectedFile)
                : user.profile_image
                ? `http://localhost:8000${user.profile_image}`
                : "https://pfpmaker.com/images/tools/ai-avatars-3.webp"
            }
            alt="Profile"
            className="w-32 h-32 rounded-full object-cover border-4 border-gray-200"
          />
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-semibold mb-1">
              Full Name
            </label>
            <input
              value={user.fullname || ""}
              readOnly
              className="w-full border rounded-lg px-4 py-2 bg-gray-50"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold mb-1">
              Email
            </label>
            <input
              value={user.email || ""}
              readOnly
              className="w-full border rounded-lg px-4 py-2 bg-gray-50"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold mb-2">
              Change Profile Picture
            </label>

            <input
              type="file"
              accept="image/*"
              onChange={(e) => {
                if (e.target.files && e.target.files.length > 0) {
                  setSelectedFile(e.target.files[0]);
                }
              }}
              className="w-full"
            />
          </div>

          <button
            onClick={handleUpload}
            className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 transition"
          >
            Upload Profile Picture
          </button>
        </div>
      </div>
    </div>
  );
};