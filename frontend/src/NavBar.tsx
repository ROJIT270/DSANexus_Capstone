import { SearchInputField } from "./components/search-field";
import { Settings, Share } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

interface NavBarProps {
  searchQuery?: string;
  onSearchChange?: (query: string) => void;
  healthStatus?: string;
  showSearch?: boolean;
  showActions?: boolean;
}

interface User {
  id: number;
  fullname: string;
  email: string;
  profile_image?: string;
}

export const NavBar = ({
  searchQuery = "",
  onSearchChange,
  healthStatus = "healthy",
  showSearch = true,
  showActions = false,
}: NavBarProps) => {
  const navigate = useNavigate();

  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const storedUser = localStorage.getItem("user");

    if (storedUser) {
      setUser(JSON.parse(storedUser));
    }
  }, []);

  return (
    <div className="flex justify-between items-center p-3 bg-white border-b border-gray-200">
      <div className="flex gap-12 items-center">
        <h3 className="text-2xl font-bold text-gray-900">DSANexus</h3>

        {showSearch && (
          <SearchInputField
            value={searchQuery}
            inputOnChange={(e) =>
              onSearchChange && onSearchChange(e.target.value)
            }
          />
        )}
      </div>

      <div className="flex gap-6 items-center">
        {/* System Health Badge */}
        <div className="flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-gray-50 border border-gray-200">
          <span
            className={`w-2.5 h-2.5 rounded-full ${
              healthStatus === "healthy"
                ? "bg-emerald-500 animate-pulse"
                : "bg-red-500"
            }`}
          ></span>

          <span className="text-gray-700">
            {healthStatus === "healthy"
              ? "Engine Connected"
              : "Engine Offline"}
          </span>
        </div>

        {showActions && (
          <>
            <Settings className="cursor-pointer text-gray-600 hover:text-black transition" />
            <Share className="cursor-pointer text-gray-600 hover:text-black transition" />
          </>
        )}

        <div className="h-6 w-[1px] bg-gray-300"></div>

        {/* Profile */}
        <div
          onClick={() => navigate("/profile")}
          className="flex gap-2 items-center cursor-pointer hover:bg-gray-100 rounded-lg px-2 py-1 transition"
        >
          <div className="text-right">
            <h3 className="font-bold text-sm text-gray-900">
              {user?.fullname || "User"}
            </h3>

            <p className="text-xs text-gray-500">
              {user?.email || ""}
            </p>
          </div>

          <img
            width={36}
            height={36}
            className="rounded-full object-cover border border-gray-300 bg-gray-100"
            src={
              user?.profile_image
                ? `http://localhost:8000${user.profile_image}`
                : "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><circle cx='50' cy='50' r='50' fill='%23E2E8F0'/><circle cx='50' cy='38' r='18' fill='%2394A3B8'/><path d='M20 85C20 66 33 60 50 60C67 60 80 85 80 85' fill='%2394A3B8'/></svg>"
            }
            alt="Avatar"
          />
        </div>
      </div>
    </div>
  );
};